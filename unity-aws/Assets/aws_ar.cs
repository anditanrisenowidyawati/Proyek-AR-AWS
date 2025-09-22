using System.Collections;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Networking;

public class HaiwellWeatherFetcher : MonoBehaviour
{
    public InputField InputFieldrainfall;
    public InputField InputFieldpar_sensor;
    public InputField InputFieldsolar_radiation;
    public InputField InputFieldpressure;
    public InputField InputFieldhumidity;
    public InputField InputFieldwind_direction;
    public InputField InputFieldwind_speed;
    public InputField InputFieldtemperature;

    string apiUrl = "http://192.168.0.165:5000/scada/aws-payload";
    string privateKey = "d715a9820486bab1";

    void Start()
    {
        StartCoroutine(FetchWeatherData());
    }

    IEnumerator FetchWeatherData()
    {
        // Tampilkan loading saat data diambil
        InputFieldrainfall.text = "Loading...";
        InputFieldpar_sensor.text = "Loading...";
        InputFieldsolar_radiation.text = "Loading...";
        InputFieldpressure.text = "Loading...";
        InputFieldhumidity.text = "Loading...";
        InputFieldwind_direction.text = "Loading...";
        InputFieldwind_speed.text = "Loading...";
        InputFieldtemperature.text = "Loading...";

        UnityWebRequest request = UnityWebRequest.Get(apiUrl);
        request.SetRequestHeader("Authorization", privateKey); // Header private key Haiwell

        yield return request.SendWebRequest();

        if (request.result == UnityWebRequest.Result.ConnectionError || request.result == UnityWebRequest.Result.ProtocolError)
        {
            string errorMsg = "Error: " + request.error;
            InputFieldrainfall.text = errorMsg;
            InputFieldpar_sensor.text = errorMsg;
            InputFieldsolar_radiation.text = errorMsg;
            InputFieldpressure.text = errorMsg;
            InputFieldhumidity.text = errorMsg;
            InputFieldwind_direction.text = errorMsg;
            InputFieldwind_speed.text = errorMsg;
            InputFieldtemperature.text = errorMsg;
        }
        else
        {
            string json = request.downloadHandler.text;
            Debug.Log("Response JSON: " + json);

            WeatherData data = JsonUtility.FromJson<WeatherData>(json);

            InputFieldrainfall.text = data.rainfall.ToString("F1") + " mm";
            InputFieldpar_sensor.text = data.par_sensor.ToString("F1") + " µmol/m²/s";
            InputFieldsolar_radiation.text = data.solar_radiation.ToString("F1") + " W/m²";
            InputFieldpressure.text = data.pressure.ToString("F1") + " hPa";
            InputFieldhumidity.text = data.humidity.ToString("F1") + " %";
            InputFieldwind_direction.text = data.wind_direction.ToString("F1") + "°";
            InputFieldwind_speed.text = data.wind_speed.ToString("F1") + " m/s";
            InputFieldtemperature.text = data.temperature.ToString("F1") + " °C";
        }
    }

    [System.Serializable]
    public class WeatherData
    {
        public float rainfall;
        public float par_sensor;
        public float solar_radiation;
        public float pressure;
        public float humidity;
        public float wind_direction;
        public float wind_speed;
        public float temperature;
    }
}
