#version 120

varying vec3 FragPos;
varying vec3 Normal;
varying vec2 TexCoord;

void main()
{
    FragPos = vec3(gl_ModelViewMatrix * gl_Vertex);
    Normal = normalize(vec3(gl_ModelViewMatrix * vec4(gl_Normal, 0.0)));
    TexCoord = gl_MultiTexCoord0.st;

    gl_Position = gl_ProjectionMatrix * vec4(FragPos, 1.0);
}
