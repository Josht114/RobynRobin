using UnityEngine;

/// <summary>
/// The main camera follows the robin. When the bear wanders out of shot, this little camera follows the bear
/// and shows it in a mini screen in the bottom-right corner. While it is showing, it is player 2's own camera:
/// the bear steers relative to it (just like the robin with the main camera), and player 2 can turn it.
/// </summary>
[RequireComponent(typeof(Camera))]
public class BearViewCamera : MonoBehaviour
{
    public PlayerController bear;
    public Camera mainCamera;

    /// <summary>Where the mini screen sits, as fractions of the screen (origin bottom-left, like Camera.rect).</summary>
    public static readonly Rect ScreenArea = new Rect(1f - 0.27f - 0.015f, 0.125f, 0.27f, 0.27f);

    public bool Showing { get; private set; }

    const float Distance = 4.2f, Height = 1.0f, ShowDelay = 0.25f, HideDelay = 0.6f;
    Camera cam;
    float yaw, pitch = 18f, offScreenTime, onScreenTime;
    bool placed;

    public static BearViewCamera Create(Transform parent, PlayerController bear, Camera mainCamera, Color sky)
    {
        var go = new GameObject("Bear View Camera");
        go.transform.SetParent(parent, false);
        var cam = go.AddComponent<Camera>();
        cam.clearFlags = RenderSettings.skybox != null ? CameraClearFlags.Skybox : CameraClearFlags.SolidColor;
        cam.backgroundColor = sky;
        cam.fieldOfView = 60f;
        cam.nearClipPlane = 0.1f;
        cam.farClipPlane = 150f;
        cam.rect = ScreenArea;
        cam.depth = mainCamera.depth + 1f; // drawn on top of the main view
        cam.enabled = false;

        var view = go.AddComponent<BearViewCamera>();
        view.bear = bear;
        view.mainCamera = mainCamera;
        view.cam = cam;
        return view;
    }

    void LateUpdate()
    {
        if (bear == null || mainCamera == null) return;

        bool playing = RobinGame.Instance == null || RobinGame.Instance.Playing;
        bool visible = BearInShot();
        // A short delay each way stops the mini screen flickering when the bear is right at the edge.
        if (visible) { onScreenTime += Time.deltaTime; offScreenTime = 0f; }
        else { offScreenTime += Time.deltaTime; onScreenTime = 0f; }

        if (!playing) Showing = false;
        else if (!Showing && offScreenTime > ShowDelay) { Showing = true; placed = false; }
        else if (Showing && onScreenTime > HideDelay) Showing = false;
        cam.enabled = Showing;
        // Whichever camera player 2 is looking through is the one their controls steer by.
        bear.cameraTransform = Showing ? transform : mainCamera.transform;
        if (Showing) Follow();
    }

    bool BearInShot()
    {
        Vector3 v = mainCamera.WorldToViewportPoint(bear.transform.position + Vector3.up * 0.5f);
        return v.z > 0f && v.x > 0.02f && v.x < 0.98f && v.y > 0.02f && v.y < 0.98f;
    }

    /// <summary>
    /// Starts behind the bear, then player 2 turns it (it does not chase the bear's heading, so steering stays steady).
    /// Pulls in if a wall is in the way.
    /// </summary>
    void Follow()
    {
        if (!placed)
        {
            yaw = bear.transform.eulerAngles.y;
            pitch = 18f;
            placed = true;
        }
        Vector2 look = RobinInput.LookBear();
        yaw += look.x;
        pitch = Mathf.Clamp(pitch - look.y, -10f, 60f);

        Vector3 pivot = bear.transform.position + Vector3.up * Height;
        Quaternion rot = Quaternion.Euler(pitch, yaw, 0f);
        Vector3 back = rot * Vector3.back;
        float distance = Distance;
        if (Physics.SphereCast(pivot, 0.25f, back, out var hit, Distance, ~0, QueryTriggerInteraction.Ignore))
            distance = Mathf.Max(0.6f, hit.distance - 0.1f);
        transform.SetPositionAndRotation(pivot + back * distance, rot);
    }
}
