#version 120

varying vec3 FragPos;
varying vec3 Normal;

uniform vec3 objectColor;
uniform vec3 sunPos;
uniform vec3 sunColor;
uniform vec3 skyColor;
uniform float fogDensity;

void main()
{
    // Iluminação Lambertiana
    vec3 norm = normalize(Normal);
    vec3 lightDir = normalize(sunPos - FragPos);
    float diff = max(dot(norm, lightDir), 0.0);
    vec3 diffuse = diff * sunColor * objectColor;

    // Ambiente
    vec3 ambient = skyColor * objectColor * 0.3;

    vec3 result = ambient + diffuse;

    // FOG (cor do céu - normal!)
    float dist = length(FragPos);
    float fogFactor = exp(-fogDensity * dist);
    result = mix(skyColor, result, fogFactor);

    gl_FragColor = vec4(result, 1.0);
}
