package com.ruoyi.web.cms;

import jakarta.validation.constraints.*;

/** Attribution travels with the image, including when it is used as the cover. */
public record ContentImage(
    @NotNull @Pattern(regexp="/profile/cms/[a-f0-9-]{36}\\.png") String url,
    @NotBlank @Size(max=300) String caption,
    @NotNull @Size(max=300) String source,
    @Min(1) @Max(10000) Integer sourcePage,
    boolean reference
) {
    @AssertTrue(message="参考图必须填写来源和页码")
    public boolean isAttributionValid() { return !reference || (source != null && !source.isBlank() && sourcePage != null); }
}
