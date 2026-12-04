package com.ruoyi.web.cms;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.time.format.ResolverStyle;
import java.util.*;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import com.ruoyi.common.exception.ServiceException;
import com.alibaba.fastjson2.JSON;

@Service
public class CmsService {
    private final JdbcTemplate db;
    private static final String FIELDS = "id,kind,locale,slug,category,title,summary,body,cover,gallery_json AS galleryJson,status,DATE_FORMAT(published_at,'%Y-%m-%d %H:%i:%s') AS publishedAt";
    private Map<String,Object> withGallery(Map<String,Object> row) {
        Object json = row.remove("galleryJson");
        row.put("gallery", json == null ? List.of() : JSON.parseArray(json.toString(), ContentImage.class));
        return row;
    }
    public CmsService(JdbcTemplate db) { this.db = db; }
    public List<Map<String,Object>> categories() {
        return db.queryForList("SELECT code,family,name_zh AS nameZh,name_en AS nameEn FROM cms_category ORDER BY sort_order,code");
    }
    public void checkScope(String kind, String locale) {
        if (!Set.of("product","news","case").contains(kind) || !CmsLocales.SUPPORTED.contains(locale))
            throw new ServiceException("Invalid content scope",400);
    }
    public Map<String,Object> list(String kind, String locale, String category, String search, int page, boolean published, String family) {
        checkScope(kind,locale);
        if (page < 1 || page > 10000 || search.length() > 100 || category.length() > 50) throw new ServiceException("Invalid query",400);
        String sql=" FROM cms_content WHERE kind=? AND locale=?";
        List<Object> params=new ArrayList<>(List.of(kind,locale));
        if (published) sql+=" AND status='published' AND published_at<=NOW()";
        if (!Set.of("", "home", "commercial").contains(family)) throw new ServiceException("Invalid family",400);
        if (!family.isBlank()) { sql+=" AND category IN (SELECT code FROM cms_category WHERE family=?)"; params.add(family); }
        if (!category.isBlank()) { sql+=" AND category=?"; params.add(category); }
        if (!search.isBlank()) { sql+=" AND (LOCATE(?,title)>0 OR LOCATE(?,summary)>0)"; params.add(search); params.add(search); }
        Long total=db.queryForObject("SELECT COUNT(*)"+sql,Long.class,params.toArray());
        params.add((page-1)*12);
        return Map.of("total",total,"rows",db.queryForList("SELECT "+FIELDS+sql+" ORDER BY published_at DESC,id DESC LIMIT 12 OFFSET ?",params.toArray()).stream().map(this::withGallery).toList(),"page",page);
    }
    public Map<String,Object> detail(String kind,String locale,String slug) {
        checkScope(kind,locale);
        var rows=db.queryForList("SELECT "+FIELDS+" FROM cms_content WHERE kind=? AND locale=? AND slug=? AND status='published' AND published_at<=NOW()",kind,locale,slug);
        if (rows.isEmpty()) throw new ServiceException("Content not found",404);
        Map<String,Object> result=withGallery(new LinkedHashMap<>(rows.get(0)));
        result.put("translations",db.queryForList("SELECT locale,slug FROM cms_content WHERE kind=? AND slug=? AND status='published' AND published_at<=NOW()",kind,slug));
        return result;
    }
    public Map<String,Object> get(long id) {
        var rows=db.queryForList("SELECT "+FIELDS+" FROM cms_content WHERE id=?",id);
        if(rows.isEmpty()) throw new ServiceException("Content not found",404);
        return withGallery(rows.get(0));
    }
    public void save(Long id, ContentInput c) {
        checkScope(c.kind(),c.locale());
        if(c.kind().equals("product")) {
            if(c.category()==null || db.queryForObject("SELECT COUNT(*) FROM cms_category WHERE code=?",Long.class,c.category())!=1)
                throw new ServiceException("请选择有效产品分类",400);
        } else if(c.category()!=null && !c.category().isBlank()) throw new ServiceException("资讯和案例本期不设置产品分类",400);
        try { LocalDateTime.parse(c.publishedAt(),DateTimeFormatter.ofPattern("uuuu-MM-dd HH:mm:ss").withResolverStyle(ResolverStyle.STRICT)); }
        catch(Exception ex) { throw new ServiceException("发布时间无效",400); }
        if (c.gallery().stream().map(ContentImage::url).distinct().count()!=c.gallery().size())
            throw new ServiceException("相册中不能重复添加同一图片",400);
        Object[] args={c.kind(),c.locale(),c.slug(),c.kind().equals("product")?c.category():null,c.title().trim(),c.summary(),c.body(),c.cover(),c.status(),c.publishedAt(),JSON.toJSONString(c.gallery())};
        try {
            if (id==null) db.update("INSERT INTO cms_content(kind,locale,slug,category,title,summary,body,cover,status,published_at,gallery_json) VALUES (?,?,?,?,?,?,?,?,?,?,?)",args);
            else {
                get(id);
                var p=new ArrayList<>(Arrays.asList(args)); p.add(id);
                db.update("UPDATE cms_content SET kind=?,locale=?,slug=?,category=?,title=?,summary=?,body=?,cover=?,status=?,published_at=?,gallery_json=? WHERE id=?",p.toArray());
            }
        } catch(DuplicateKeyException ex) { throw new ServiceException("该类型和语言的 URL 标识已存在",409); }
    }
    public void remove(long id) {
        if(db.update("DELETE FROM cms_content WHERE id=?",id)!=1) throw new ServiceException("Content not found",404);
    }
    public Map<String,Object> inquiry(InquiryInput i) {
        String hash;
        try {
            // Length prefix makes field boundaries unambiguous, even when input contains separators.
            StringBuilder payload=new StringBuilder();
            for(String s:List.of(i.locale(),i.name().trim(),i.email().trim(),i.company().trim(),i.product().trim(),i.message().trim())) payload.append(s.length()).append(':').append(s);
            hash=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(payload.toString().getBytes(StandardCharsets.UTF_8)));
        } catch(Exception ex) { throw new IllegalStateException(ex); }
        try {
            db.update("INSERT INTO cms_inquiry(request_id,payload_hash,locale,name,email,company,product,message) VALUES (?,?,?,?,?,?,?,?)",i.requestId(),hash,i.locale(),i.name().trim(),i.email().trim(),i.company().trim(),i.product().trim(),i.message().trim());
        } catch(DuplicateKeyException ex) {
            String existing=db.queryForObject("SELECT payload_hash FROM cms_inquiry WHERE request_id=?",String.class,i.requestId());
            if(!hash.equals(existing)) throw new ServiceException("Request ID already used for different content",409);
        }
        return Map.of("receipt",i.requestId());
    }
    public Map<String,Object> inquiries(String status,int page) {
        if(page<1||page>10000||!Set.of("","new","contacted","closed").contains(status)) throw new ServiceException("Invalid query",400);
        String where=status.isBlank()?"":" WHERE status=?";
        Object[] p=status.isBlank()?new Object[]{}:new Object[]{status};
        Long count=db.queryForObject("SELECT COUNT(*) FROM cms_inquiry"+where,Long.class,p);
        var params=new ArrayList<>(Arrays.asList(p));params.add((page-1)*12);
        return Map.of("total",count,"rows",db.queryForList("SELECT id,locale,name,email,company,product,message,status,note,DATE_FORMAT(created_at,'%Y-%m-%d %H:%i:%s') AS createdAt FROM cms_inquiry"+where+" ORDER BY created_at DESC,id DESC LIMIT 12 OFFSET ?",params.toArray()));
    }
    public void followup(long id,String status,String note) {
        if(db.queryForObject("SELECT COUNT(*) FROM cms_inquiry WHERE id=?",Long.class,id)==0) throw new ServiceException("Inquiry not found",404);
        db.update("UPDATE cms_inquiry SET status=?,note=? WHERE id=?",status,note,id);
    }
}
