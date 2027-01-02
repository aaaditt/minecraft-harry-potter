#version 330
#extension GL_ARB_separate_shader_objects : require
uniform sampler2D InSampler;
layout(std140) uniform MoodConfig { vec3 Low; float Grey; vec3 High; float Gain; float Contrast; };
layout(location = 0) in vec2 texCoord;
layout(location = 0) out vec4 fragColor;
void main() {
    vec3 src = texture(InSampler, texCoord).rgb;
    float l = dot(src, vec3(0.299, 0.587, 0.114));
    vec3 c = mix(src, vec3(l), Grey);
    c = (c - 0.45) * Contrast + 0.45;
    c = max(c, 0.0) * Gain;
    float m = clamp(dot(c, vec3(0.299, 0.587, 0.114)), 0.0, 1.0);
    c = c * High + Low * (1.0 - m) * (1.0 - m);
    // flames, lit windows and spells are bright and full of colour: they keep most of themselves and glow in the gloom
    float hi = max(src.r, max(src.g, src.b)), lo = min(src.r, min(src.g, src.b));
    float pure = smoothstep(0.72, 0.95, hi) * smoothstep(0.40, 0.70, (hi - lo) / max(hi, 0.001));
    fragColor = vec4(clamp(mix(c, src, pure * 0.8), 0.0, 1.0), 1.0);
}
