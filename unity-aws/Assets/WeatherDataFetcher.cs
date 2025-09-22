using UnityEngine;
using UnityEngine.Networking;
using UnityEngine.UI;
using System.Collections;
using System;
using System.Collections.Generic;

public class WeatherDataFetcher : MonoBehaviour
{
    // URL API. Gunakan 127.0.0.1 (localhost) untuk koneksi lokal.
    public string apiUrl = "http://127.0.0.1:5000/scada/aws-latest/";

    // Deklarasi variabel untuk InputField UI
    public InputField inputHumidity;
    public InputField inputParSensor;
    public InputField inputPressure;
    public InputField inputRainfall;
    public InputField inputSolarRadiation;
    public InputField inputTemperature;
    public InputField inputWindDirection;
    public InputField inputWindSpeed;

    [System.Serializable]
    public class AwsData
    {
        public float humidity;
        public float par_sensor;
        public float pressure;
        public float rainfall;
        public float solar_radiation;
        public float temperature;
        public float wind_direction;
        public float wind_speed;
    }
    
    // Kelas wadah untuk respons API yang mengembalikan array
    [System.Serializable]
    public class AwsDataList
    {
        public List<AwsData> data;
    }

    void Start()
    {
        // Memulai loop coroutine untuk mengambil data setiap detik
        StartCoroutine(UpdateLoop());
    }

    private IEnumerator UpdateLoop()
    {
        while (true)
        {
            yield return StartCoroutine(FetchAwsData());
            yield return new WaitForSeconds(1f); // Jeda 1 detik
        }
    }

    private IEnumerator FetchAwsData()
    {
        using (UnityWebRequest request = UnityWebRequest.Get(apiUrl))
        {
            yield return request.SendWebRequest();

            if (request.result != UnityWebRequest.Result.Success)
            {
                // Memberi log error yang lebih spesifik
                Debug.LogError($"❌ Gagal mengambil data dari {apiUrl}: {request.error}");
            }
            else
            {
                string json = request.downloadHandler.text;
                try
                {
                    AwsData latestData = null;
                    
                    // Cek jika respons adalah objek tunggal atau array
                    if (json.Trim().StartsWith("{"))
                    {
                        latestData = JsonUtility.FromJson<AwsData>(json);
                    }
                    else
                    {
                        AwsDataList dataList = JsonUtility.FromJson<AwsDataList>(json);
                        if (dataList != null && dataList.data != null && dataList.data.Count > 0)
                        {
                            latestData = dataList.data[0];
                        }
                        else
                        {
                            Debug.LogError("⚠️ Respons API kosong atau format tidak terduga.");
                            yield break;
                        }
                    }

                    if (latestData != null)
                    {
                        UpdateUI(latestData);
                    }
                    else
                    {
                        Debug.LogError("⚠️ Parsing JSON gagal. Data mungkin tidak valid.");
                    }
                }
                catch (Exception e)
                {
                    Debug.LogError("❌ Kesalahan saat parse JSON: " + e.Message);
                }
            }
        }
    }

    private void UpdateUI(AwsData data)
    {
        // Memastikan referensi InputField tidak null sebelum memperbarui teks
        if (inputHumidity) inputHumidity.text = $"{data.humidity:F1}";
        if (inputParSensor) inputParSensor.text = $"{data.par_sensor:F1}";
        if (inputPressure) inputPressure.text = $"{data.pressure:F1}";
        if (inputRainfall) inputRainfall.text = $"{data.rainfall:F1}";
        if (inputSolarRadiation) inputSolarRadiation.text = $"{data.solar_radiation:F1}";
        if (inputTemperature) inputTemperature.text = $"{data.temperature:F1}";
        if (inputWindDirection) inputWindDirection.text = $"{data.wind_direction:F1}";
        if (inputWindSpeed) inputWindSpeed.text = $"{data.wind_speed:F1}";
    }
}
