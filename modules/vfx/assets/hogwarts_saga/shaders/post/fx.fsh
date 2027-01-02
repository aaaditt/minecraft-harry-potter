#version 330
#extension GL_ARB_separate_shader_objects : require
#include <minecraft:globals.glsl>
uniform sampler2D InSampler;
layout(std140) uniform FxConfig { vec3 Tint; float Grey; float Contrast; float Blur; float Wave; float Rim; float Lift; };
layout(location = 0) in vec2 texCoord;
layout(location = 0) out vec4 fragColor;
void main() {
    float t = GameTime * 24000.0;
    vec2 uv = texCoord;
    vec2 c = uv - 0.5;
    float d = length(c) * 1.414;
    if (Wave > 0.0) uv += vec2(sin(uv.y * 14.0 + t * 0.11), cos(uv.x * 11.0 + t * 0.09)) * Wave * smoothstep(0.1, 0.9, d);
    vec3 col = texture(InSampler, uv).rgb;
    if (Blur > 0.0) {
        // eight taps on a ring, wider towards the rim, so that the middle stays readable
        vec2 r = vec2(ScreenSize.y / ScreenSize.x, 1.0) * Blur * (0.35 + d);
        vec3 s = texture(InSampler, uv + r * vec2(1.0, 0.0)).rgb + texture(InSampler, uv - r * vec2(1.0, 0.0)).rgb + texture(InSampler, uv + r * vec2(0.0, 1.0)).rgb + texture(InSampler, uv - r * vec2(0.0, 1.0)).rgb
               + texture(InSampler, uv + r * vec2(0.7, 0.7)).rgb + texture(InSampler, uv - r * vec2(0.7, 0.7)).rgb + texture(InSampler, uv + r * vec2(0.7, -0.7)).rgb + texture(InSampler, uv - r * vec2(0.7, -0.7)).rgb;
        col = mix(col, s / 8.0, 0.75);
    }
    float l = dot(col, vec3(0.299, 0.587, 0.114));
    col = mix(col, l * Tint, Grey);
    col = (col - 0.5) * Contrast + 0.5 + Lift;
    col *= 1.0 - Rim * smoothstep(0.35, 1.05, d);
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
