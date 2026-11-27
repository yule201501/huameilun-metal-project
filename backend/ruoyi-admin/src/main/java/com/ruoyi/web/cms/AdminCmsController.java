package com.ruoyi.web.cms;

import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;
import com.ruoyi.common.annotation.Log;
import com.ruoyi.common.enums.BusinessType;
import com.ruoyi.common.core.domain.AjaxResult;

@RestController
@RequestMapping("/cms")
public class AdminCmsController {
    private final CmsService cms;
    public AdminCmsController(CmsService cms) { this.cms=cms; }
    @PreAuthorize("@ss.hasPermi('cms:content:list')")
    @GetMapping("/contents") public AjaxResult list(@RequestParam String kind,@RequestParam String locale,@RequestParam(defaultValue="") String category,@RequestParam(defaultValue="") String search,@RequestParam(defaultValue="1") int page) { return AjaxResult.success(cms.list(kind,locale,category,search,page,false,"")); }
    @PreAuthorize("@ss.hasPermi('cms:content:list')")
    @GetMapping("/contents/{id}") public AjaxResult get(@PathVariable long id) { return AjaxResult.success(cms.get(id)); }
    @PreAuthorize("@ss.hasPermi('cms:content:edit')")
    @Log(title="网站内容",businessType=BusinessType.INSERT)
    @PostMapping("/contents") public AjaxResult add(@Valid @RequestBody ContentInput input) { cms.save(null,input);return AjaxResult.success(); }
    @PreAuthorize("@ss.hasPermi('cms:content:edit')")
    @Log(title="网站内容",businessType=BusinessType.UPDATE)
    @PutMapping("/contents/{id}") public AjaxResult edit(@PathVariable long id,@Valid @RequestBody ContentInput input) { cms.save(id,input);return AjaxResult.success(); }
    @PreAuthorize("@ss.hasPermi('cms:content:remove')")
    @Log(title="网站内容",businessType=BusinessType.DELETE)
    @DeleteMapping("/contents/{id}") public AjaxResult remove(@PathVariable long id) { cms.remove(id);return AjaxResult.success(); }
    @PreAuthorize("@ss.hasPermi('cms:inquiry:list')")
    @GetMapping("/inquiries") public AjaxResult inquiries(@RequestParam(defaultValue="") String status,@RequestParam(defaultValue="1") int page) { return AjaxResult.success(cms.inquiries(status,page)); }
    public record Followup(@NotNull @Pattern(regexp="new|contacted|closed") String status,@NotNull @Size(max=2000) String note) {}
    @PreAuthorize("@ss.hasPermi('cms:inquiry:edit')")
    @Log(title="询盘跟进",businessType=BusinessType.UPDATE,isSaveRequestData=false,isSaveResponseData=false)
    @PutMapping("/inquiries/{id}") public AjaxResult followup(@PathVariable long id,@Valid @RequestBody Followup input) { cms.followup(id,input.status(),input.note());return AjaxResult.success(); }
}
