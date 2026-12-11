using Unravel.Core;

namespace NavigationSample
{
    /// <summary>
    /// A gate to a scene beside the playground, such as the Far Field: loads the scene when the hero comes to the gate,
    /// and unloads it when the hero is back on the plaza. The scene's baked tiles go in a few a frame, the nearest the
    /// camera first, and join the playground's at the border; unloaded, they go at once.
    /// </summary>
    public class FarGate : ScriptComponent
    {
        [Tooltip("The scene loaded beside the playground.")]
        public Scene farField;

        [Tooltip("What the gate's label calls the scene.")]
        public string placeName = "Far Field";

        [Tooltip("The scene loads while the hero is within this many meters of the gate.")]
        public float loadRadius = 28.0f;

        [Tooltip("The middle of the plaza: the scene unloads when the hero comes within Unload Radius of it.")]
        public Entity home;

        [Tooltip("The scene unloads while the hero is within this many meters of the plaza's middle.")]
        public float unloadRadius = 16.0f;

        [Tooltip("A Text that says whether the Far Field is loaded.")]
        public Entity label;

        private SceneInstance loaded;
        private bool isLoaded;
        private TextComponent text;

        public override void OnStart()
        {
            text = label ? label.GetComponent<TextComponent>() : null;
            ShowState();
        }

        public override void OnUpdate()
        {
            var hero = Hero.current;
            if (hero == null || farField == null)
            {
                return;
            }
            Vector3 at = hero.transform.position;
            if (!isLoaded && Flat(at - transform.position) <= loadRadius)
            {
                loaded = Scene.LoadSceneAdditive(farField);
                isLoaded = true;
                ShowState();
            }
            else if (isLoaded && home && Flat(at - home.transform.position) <= unloadRadius)
            {
                Scene.UnloadScene(loaded);
                isLoaded = false;
                ShowState();
            }
        }

        private static float Flat(Vector3 offset)
        {
            offset.y = 0.0f;
            return offset.magnitude;
        }

        private void ShowState()
        {
            if (text != null)
            {
                text.text = isLoaded
                    ? string.Format("The {0} is loaded: its tiles joined the playground's at the border.", placeName)
                    : string.Format("The {0} loads when you come to the gate, and unloads when you go back to the plaza.",
                                    placeName);
            }
        }
    }
}
