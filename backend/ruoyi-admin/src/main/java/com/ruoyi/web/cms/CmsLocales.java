package com.ruoyi.web.cms;

import java.util.Set;

/** Supported locales shared by content and enquiry validation. */
public final class CmsLocales {
    private CmsLocales() {}
    public static final String PATTERN = "zh-CN|en|zh-TW|es|ko|ar|hi";
    public static final Set<String> SUPPORTED = Set.of(PATTERN.split("\\|"));
}

