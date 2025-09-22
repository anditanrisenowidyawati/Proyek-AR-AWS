using UnityEngine;
using UnityEngine.UI;

namespace BarGraph {
    public class GraphBox : MonoBehaviour {
        [Header("Graph Box Settings")]
        public Text labelText;
        public Image barImage;

        private float maxHeight = 200f; // tinggi maksimal bar
        private float currentValue = 0f;

        public void SetValue(float value, float maxValue) {
            currentValue = value;
            float normalized = Mathf.Clamp01(value / maxValue);

            if (barImage != null) {
                RectTransform rt = barImage.GetComponent<RectTransform>();
                rt.sizeDelta = new Vector2(rt.sizeDelta.x, normalized * maxHeight);
            }

            if (labelText != null) {
                labelText.text = value.ToString("F1");
            }
        }

        public float GetValue() {
            return currentValue;
        }
    }
}
