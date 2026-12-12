// =========================================================================
// SCRIPT: wifi_interferer.csc (Generador de Interferencia Wi-Fi 802.11b)
// Ubicación: Planta Industrial de Postcosecha (Entorno A - 2.4 GHz)
// Función: Emite ráfagas continuas de tráfico ERP saturando la banda 2.4 GHz
// =========================================================================
atget id myid
loop
mark 1
data ruido WIFI_ERP_BURST myid 2412
send ruido *
delay 150
mark 0
delay 100
