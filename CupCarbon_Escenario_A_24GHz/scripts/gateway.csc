// =========================================================================
// SCRIPT: gateway.csc (Nodo Coordinador / Pasarela TIC - ID 1)
// Arquitectura: WSN Smart Farming Pastaza - Enrutamiento Multi-Salto
// Función: Escucha permanente, recepción de telemetría (humedad del suelo),
//          conteo de paquetes recibidos (PDR) y registro en archivo de salida.
// =========================================================================
set rx_count 0
atget id myid
print Gateway_TIC_Activo
loop
// Recepción bloqueante con ventana de espera de 2000 ms
receive pkt 2000
if (pkt != "")
  // Desempaquetado de trama estructurada: ORIGEN#SALTO#HUMEDAD#TEMP
  rdata pkt origen salto hum temp
  inc rx_count
  mark 1
  printfile GW_RX origen salto hum temp rx_count
  cprint GW_RX origen hum rx_count
  delay 150
  mark 0
end
