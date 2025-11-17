#version 120

varying vec3 FragPos;
varying vec3 Normal;
varying vec2 TexCoord;

uniform vec3 sunPos;
uniform vec3 sunColor;
uniform vec3 skyColor;
uniform float fogDensity;

void main()
{
    // COR VERDE BASE - SEMPRE VISÍVEL!
    vec3 grassColor = vec3(0.2, 0.7, 0.15);

    // Variação de cor baseada na altura (Y da posição)
    float heightFactor = clamp((FragPos.y + 10.0) / 15.0, 0.0, 1.0);
    grassColor = mix(vec3(0.15, 0.5, 0.1), vec3(0.3, 0.75, 0.2), heightFactor);

    // Iluminação Lambertiana
    vec3 norm = normalize(Normal);
    vec3 lightDir = normalize(sunPos - FragPos);
    float diff = max(dot(norm, lightDir), 0.0);

    // Garantir mínimo de luz ambiente - SEMPRE VERDE!
    float minLight = 0.4;  // Mínimo 40% de iluminação (mesmo à noite)
    diff = max(diff, minLight);

    // Aplicar iluminação COM MÍNIMO GARANTIDO
    vec3 diffuse = diff * sunColor * grassColor;

    // Luz ambiente FORTE (mesmo à noite)
    vec3 ambient = vec3(0.2, 0.4, 0.15) * grassColor * 0.5;

    // Garantir que NUNCA fica preto - sempre tem verde
    vec3 result = ambient + diffuse;
    result = max(result, vec3(0.15, 0.35, 0.1));  // Mínimo de verde

    // FOG do céu (skyColor - normal!)
    float dist = length(FragPos);
    float fogFactor = exp(-fogDensity * dist);
    result = mix(skyColor, result, fogFactor);

    // FORÇA Verde mesmo à noite na base
    if (FragPos.y < -5.0) {
        result = mix(result, vec3(0.2, 0.5, 0.12), 0.3);
    }

    gl_FragColor = vec4(result, 1.0);
}
