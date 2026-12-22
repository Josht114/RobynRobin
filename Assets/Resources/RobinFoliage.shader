// Leaves, petals and grass in The Garden: seen from both sides, cut out round the leaves, and swaying a little in the
// breeze (how far is painted into the models' vertex alpha by BlenderSources/garden_kit.py).
Shader "Robin/Foliage"
{
    Properties
    {
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _MainTex ("Texture", 2D) = "white" {}
        _Cutoff ("Cut out below", Range(0, 1)) = 0.4
        _Glossiness ("Smoothness", Range(0, 1)) = 0.1
        _Wind ("Wind", Range(0, 2)) = 1
    }

    SubShader
    {
        Tags { "Queue" = "AlphaTest" "RenderType" = "TransparentCutout" "IgnoreProjector" = "True" }
        LOD 200
        Cull Off

        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows vertex:vert addshadow
        #pragma target 3.0

        sampler2D _MainTex;
        half4 _Color;
        half _Cutoff, _Glossiness, _Wind;

        struct Input { float2 uv_MainTex; float4 color : COLOR; fixed facing : VFACE; };

        void vert(inout appdata_full v)
        {
            float3 p = mul(unity_ObjectToWorld, v.vertex).xyz;
            float t = _Time.y;
            float3 sway = float3(sin(t * 1.1 + p.x * 0.35 + p.z * 0.25), 0.35 * sin(t * 2.3 + p.x * 1.7 + p.y), cos(t * 0.9 + p.z * 0.4));
            v.vertex.xyz += mul((float3x3)unity_WorldToObject, sway * (0.06 * v.color.a * _Wind));
        }

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            half4 c = tex2D(_MainTex, IN.uv_MainTex);
            clip(c.a - _Cutoff);
            o.Albedo = saturate(c.rgb * _Color.rgb) * sqrt(saturate(IN.color.r));
            // Petals and single leaves are lit on the side you see. Leaf sprays (the cut-out ones) are always lit as
            // part of the bush they belong to, or half of them would look black.
            o.Normal = half3(0, 0, (_Cutoff > 0.01 || IN.facing > 0) ? 1 : -1);
            o.Smoothness = _Glossiness;
        }
        ENDCG
    }
    FallBack "Legacy Shaders/Transparent/Cutout/VertexLit"
}
