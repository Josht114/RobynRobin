// Stone, timber, clay, metal, fur, cloth, sweets... in every level: texture x tint, surface detail, and soft creases painted into
// the models' vertex colours by BlenderSources/garden_kit.py.
Shader "Robin/GardenSolid"
{
    Properties
    {
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _MainTex ("Texture", 2D) = "white" {}
        [Normal] _BumpMap ("Surface detail", 2D) = "bump" {}
        _BumpScale ("Detail strength", Float) = 1
        _Glossiness ("Smoothness", Range(0, 1)) = 0.1
        _Metallic ("Metallic", Range(0, 1)) = 0
        _Glow ("Glow", Float) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 200

        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows
        #pragma target 3.0

        sampler2D _MainTex, _BumpMap;
        half4 _Color;
        half _BumpScale, _Glossiness, _Metallic, _Glow;

        struct Input { float2 uv_MainTex; float4 color : COLOR; };

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            half shade = sqrt(saturate(IN.color.r));
            o.Albedo = saturate(tex2D(_MainTex, IN.uv_MainTex).rgb * _Color.rgb) * shade;
            o.Normal = UnpackScaleNormal(tex2D(_BumpMap, IN.uv_MainTex), _BumpScale);
            o.Metallic = _Metallic;
            o.Smoothness = _Glossiness;
            o.Occlusion = shade;
            o.Emission = o.Albedo * _Glow;
        }
        ENDCG
    }
    FallBack "Standard"
}
