package com.ruoyi.web.cms;

import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.*;
import com.ruoyi.common.annotation.Anonymous;
import com.ruoyi.common.annotation.RateLimiter;
import com.ruoyi.common.core.domain.AjaxResult;

@Anonymous
@RestController
@RequestMapping("/public")
public class PublicCmsController {
    private final CmsService cms;
    public PublicCmsController(CmsService cms) { this.cms=cms; }
    @GetMapping("/categories") public AjaxResult categories() { return AjaxResult.success(cms.categories()); }
    @GetMapping("/contents") public AjaxResult list(@RequestParam String kind,@RequestParam String locale,@RequestParam(defaultValue="") String category,@RequestParam(defaultValue="") String search,@RequestParam(defaultValue="1") int page,@RequestParam(defaultValue="") String family) {
        return AjaxResult.success(cms.list(kind,locale,category,search,page,true,family));
    }
    @GetMapping("/contents/{kind}/{locale}/{slug}") public AjaxResult detail(@PathVariable String kind,@PathVariable String locale,@PathVariable String slug) {
        return AjaxResult.success(cms.detail(kind,locale,slug));
    }
    // Shared site-wide budget deliberately ignores spoofable forwarded IP headers.
    @RateLimiter(time=60,count=20)
    @PostMapping("/inquiries") public AjaxResult inquiry(@Valid @RequestBody InquiryInput input) { return AjaxResult.success(cms.inquiry(input)); }
}
