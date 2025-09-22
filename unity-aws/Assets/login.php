<?php
$host = "localhost";
$user = "root";
$password = "";
$database = "scada_aws_data";

// Koneksi ke database
$conn = new mysqli($host, $user, $password, $database);

// Cek koneksi
if ($conn->connect_error) {
    die("Connection failed: " . $conn->connect_error);
}

// Ambil data dari request Unity
$username = $_POST['username'];
$password = $_POST['password'];

// Query ke database
$sql = "SELECT * FROM users WHERE username='$username' AND password='$password'";
$result = $conn->query($sql);

// Cek hasil
if ($result->num_rows > 0) {
    echo "success";
} else {
    echo "failed";
}

$conn->close();
?>