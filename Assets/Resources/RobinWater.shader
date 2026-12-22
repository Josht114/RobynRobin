// Ponds, rivers, pools and the sea: rippling, shiny water with dancing light lines, in each level's own water colour.
Shader "Robin/Water"
{
    Properties
    {
        _Color ("Colour", Color) = (0.3, 0.6, 0.8, 1)
        _Lines ("Light lines", Range(0, 1)) = 0.35
        _Scale ("Ripples per metre", Float) = 0.55
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 200

        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows
        #pragma target 3.0

        half4 _Color;
        half _Lines;
        float _Scale;

        struct Input { float3 worldPos; float3 worldNormal; INTERNAL_DATA };

        // The slope of four crossing waves.
        float2 Slope(float2 p, float t)
        {
            float2 s = 0;
            s += float2(0.8, 0.6) * cos(dot(p, float2(0.8, 0.6)) * 2.1 + t * 1.1);
            s += float2(-0.5, 0.87) * cos(dot(p, float2(-0.5, 0.87)) * 3.3 - t * 1.4 + 1.7);
            s += float2(0.97, -0.26) * cos(dot(p, float2(0.97, -0.26)) * 5.2 + t * 1.9 + s.x) * 0.7;
            s += float2(-0.7, -0.71) * cos(dot(p, float2(-0.7, -0.71)) * 7.9 + t * 2.3 + s.y) * 0.5;
            return s;
        }

        // Bright wandering lines, like sunlight on the bottom of a pool.
        float Lines(float2 p, float t)
        {
            float2 i = p;
            float c = 0;
            for (int n = 1; n <= 3; n++)
            {
                float k = t * (1.0 - 0.8 / n);
                i = p + float2(cos(k - i.x) + sin(k + i.y), sin(k - i.y) + cos(k + i.x));
                float2 q = float2(sin(i.x + k), cos(i.y + k));
                c += abs(q.x * q.y) < 0.5 ? pow(1 - abs(q.x + q.y) * 0.5, 7) : 0;
            }
            return saturate(c * 0.6);
        }

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            float2 p = IN.worldPos.xz * _Scale;
            float away = distance(IN.worldPos, _WorldSpaceCameraPos);
            float near = saturate(1 - away / 45);           // calm in the distance, so it never sparkles
            float2 s = Slope(p * 2, _Time.y);
            float light = Lines(p * 2 + s * 0.12, _Time.y * 0.6) * (0.25 + 0.75 * near);
            o.Normal = normalize(float3(-s * 0.075 * near, 1));
            half3 deep = _Color.rgb * (0.80 + 0.07 * (s.x + s.y) * near);
            o.Albedo = saturate(lerp(deep, lerp(_Color.rgb, 1, 0.55), light * _Lines));
            o.Metallic = 0;
            o.Smoothness = 0.86;
            o.Emission = o.Albedo * 0.12;
        }
        ENDCG
    }
    FallBack "Standard"
}
