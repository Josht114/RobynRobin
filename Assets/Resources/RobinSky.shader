// A soft gradient sky: deeper colour overhead, fading to the fog colour at the horizon, with a glowing sun.
Shader "Robin/GradientSky"
{
    Properties
    {
        _Top ("Top", Color) = (0.25, 0.5, 0.9, 1)
        _Horizon ("Horizon", Color) = (0.7, 0.85, 1, 1)
        _Bottom ("Bottom", Color) = (0.5, 0.6, 0.7, 1)
        _SunColor ("Sun Colour", Color) = (1, 0.95, 0.8, 1)
        _SunDir ("Sun Direction", Vector) = (0, 0.5, 1, 0)
        _SunSize ("Sun Size", Float) = 600
        _SunGlow ("Sun Glow", Float) = 0.35
    }

    SubShader
    {
        Tags { "Queue" = "Background" "RenderType" = "Background" "PreviewType" = "Skybox" }
        Cull Off ZWrite Off

        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            float4 _Top, _Horizon, _Bottom, _SunColor, _SunDir;
            float _SunSize, _SunGlow;

            struct appdata { float4 vertex : POSITION; };
            struct v2f { float4 pos : SV_POSITION; float3 dir : TEXCOORD0; };

            v2f vert(appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.dir = v.vertex.xyz;
                return o;
            }

            half4 frag(v2f i) : SV_Target
            {
                float3 d = normalize(i.dir);
                float y = d.y;
                float3 col = y > 0 ? lerp(_Horizon.rgb, _Top.rgb, pow(saturate(y), 0.55))
                                   : lerp(_Horizon.rgb, _Bottom.rgb, saturate(-y * 4));
                float s = saturate(dot(d, normalize(_SunDir.xyz)));
                col += _SunColor.rgb * (pow(s, _SunSize) * 3 + pow(s, 12) * _SunGlow) * saturate(y * 8 + 0.3);
                return half4(col, 1);
            }
            ENDCG
        }
    }
    Fallback Off
}
