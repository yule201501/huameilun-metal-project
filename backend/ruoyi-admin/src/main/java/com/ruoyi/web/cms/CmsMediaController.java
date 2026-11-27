package com.ruoyi.web.cms;

import java.awt.image.BufferedImage;
import java.nio.file.*;
import java.util.*;
import javax.imageio.*;
import javax.imageio.stream.ImageInputStream;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import com.ruoyi.common.config.RuoYiConfig;
import com.ruoyi.common.core.domain.AjaxResult;
import com.ruoyi.common.exception.ServiceException;

@RestController
@RequestMapping("/cms/media")
public class CmsMediaController {
    @PostMapping @PreAuthorize("@ss.hasPermi('cms:media:upload')")
    public AjaxResult upload(@RequestParam MultipartFile file) throws Exception {
        if(file.isEmpty() || file.getSize()>5*1024*1024) throw new ServiceException("图片必须小于 5MB",400);
        try(ImageInputStream stream=ImageIO.createImageInputStream(file.getInputStream())) {
            Iterator<ImageReader> readers=ImageIO.getImageReaders(stream);
            if(!readers.hasNext()) throw new ServiceException("请选择 JPEG 或 PNG 图片",400);
            ImageReader reader=readers.next();
            try {
                if(!Set.of("jpeg","png").contains(reader.getFormatName().toLowerCase(Locale.ROOT))) throw new ServiceException("请选择 JPEG 或 PNG 图片",400);
                reader.setInput(stream);
                int w=reader.getWidth(0),h=reader.getHeight(0);
                if(w<1||h<1||w>8000||h>8000||(long)w*h>20000000) throw new ServiceException("图片不得超过 2000 万像素或单边 8000px",400);
                BufferedImage decoded=reader.read(0);
                Path dir=Paths.get(RuoYiConfig.getProfile(),"cms");Files.createDirectories(dir);
                String name=UUID.randomUUID()+".png";
                if(!ImageIO.write(decoded,"png",dir.resolve(name).toFile())) throw new IllegalStateException("Image encoder unavailable");
                return AjaxResult.success(Map.of("url","/profile/cms/"+name));
            } finally { reader.dispose(); }
        }
    }
}
