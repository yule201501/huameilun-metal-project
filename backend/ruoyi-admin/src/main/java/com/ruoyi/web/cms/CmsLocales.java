package com.ruoyi.web.cms;

import java.util.Set;

/** Supported locales shared by content and enquiry validation. This branch serves Russian only. */
public final class CmsLocales {
    private CmsLocales() {}
    public static final String PATTERN = "ru";
    public static final Set<String> SUPPORTED = Set.of(PATTERN.split("\\|"));
}

