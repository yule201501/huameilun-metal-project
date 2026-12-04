package com.ruoyi.web.cms;

import jakarta.validation.constraints.*;

public record InquiryInput(
    @NotNull @Pattern(regexp="[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}") String requestId,
    @NotNull @Pattern(regexp=CmsLocales.PATTERN) String locale,
    @NotBlank @Size(max=80) String name,
    @NotBlank @Email @Size(max=254) String email,
    @NotNull @Size(max=160) String company,
    @NotNull @Size(max=200) String product,
    @NotBlank @Size(min=10,max=5000) String message,
    @AssertTrue boolean consent,
    @NotNull @Size(max=0) String website
) {}
