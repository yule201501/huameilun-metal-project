package com.ruoyi.web.cms;

import jakarta.validation.constraints.*;

/** Language variants share a stable slug; plain text deliberately avoids stored HTML. */
public record ContentInput(
    @NotNull @Pattern(regexp="product|news|case") String kind,
    @NotNull @Pattern(regexp="zh-CN|en") String locale,
    @NotNull @Pattern(regexp="[a-z0-9]+(?:-[a-z0-9]+)*") @Size(max=100) String slug,
    @Size(max=50) String category,
    @NotBlank @Size(max=200) String title,
    @NotNull @Size(max=600) String summary,
    @NotNull @Size(max=20000) String body,
    @NotNull @Pattern(regexp="^$|/profile/cms/[a-f0-9-]{36}\\.png") String cover,
    @NotNull @Pattern(regexp="draft|published") String status,
    @NotNull @Pattern(regexp="\\d{4}-\\d{2}-\\d{2} \\d{2}:\\d{2}:\\d{2}") String publishedAt
) {}
