using UnityEngine;

namespace BarGraphScripts   // ganti nama namespace biar tidak bentrok
{
    public class BarGraphManager : MonoBehaviour
    {
        public GameObject barPrefab;
        public Transform barParent;

        private void Start()
        {
            // Contoh data (nanti bisa ambil dari DB atau API)
            float[] values = { 5f, 10f, 7f, 3f };

            GenerateBars(values);
        }

        public void GenerateBars(float[] values)
        {
            // Hapus bar lama kalau ada
            foreach (Transform child in barParent)
            {
                Destroy(child.gameObject);
            }

            // Spawn bar baru
            for (int i = 0; i < values.Length; i++)
            {
                GameObject bar = Instantiate(barPrefab, barParent);
                bar.transform.localScale = new Vector3(1, values[i], 1);
                bar.transform.localPosition = new Vector3(i * 2, values[i] / 2f, 0);
            }
        }
    }
}
