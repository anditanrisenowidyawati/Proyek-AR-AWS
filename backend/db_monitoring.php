<?php
$host = "localhost";
$user = "root"; // default MySQL user XAMPP
$pass = "";
$dbname = "db_monitoring";

$conn = mysqli_connect($host, $user, $pass, $dbname);

if (!$conn) {
    die("Connection failed: " . mysqli_connect_error());
}
?>