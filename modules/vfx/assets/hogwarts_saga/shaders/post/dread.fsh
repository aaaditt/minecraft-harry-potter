#version 330
#extension GL_ARB_separate_shader_objects : require
uniform sampler2D InSampler;
layout(std140) uniform DreadConfig { float Drain; float Chill; float Crush; float Rim; };
layout(location = 0) in vec2 texCoord;
layout(location = 0) out vec4 fragColor;
void main() {
    vec3 col = texture(InSampler, texCoord).rgb;
    float hi = max(col.r, max(col.g, col.b)), lo = min(col.r, min(col.g, col.b));
    float l = dot(col, vec3(0.299, 0.587, 0.114));
    // his eyes, his curses and every warning on the ground are strong pure colours: they keep them, and stand out all the more
    float pure = smoothstep(0.42, 0.72, hi) * smoothstep(0.45, 0.75, (hi - lo) / max(hi, 0.001));
    vec3 grey = l * mix(vec3(1.0), vec3(0.90, 0.97, 1.06), Chill);
    vec3 dead = mix(col, grey, Drain);
    dead = mix(dead, dead * dead * (3.0 - 2.0 * dead), Crush);
    float d = length(texCoord - 0.5) * 1.414;
    dead *= 1.0 - Rim * smoothstep(0.40, 1.05, d);
    fragColor = vec4(clamp(mix(dead, col, pure), 0.0, 1.0), 1.0);
}
