// =========================================================================
// SCRIPT: mote_relay_1.csc (Nodos Relays Cercanos Capa 1 - IDs 2, 3 y 4)
// Distancia al Gateway: ~390 m | Función: Sensado local + Reenvío al Gateway
// =========================================================================
atget id myid
set nexthop 1
set ciclo 0
set tx_count 0
loop
// Ventana de escucha para reenviar tráfico multi-salto hacia el Gateway (ID 1)
receive pkt 1200
if (pkt != "")
  rdata pkt origen saltos hum temp
  inc saltos
  data fwd origen saltos hum temp
  mark 1
  send fwd nexthop
  delay 120
  mark 0
end
inc ciclo
// Cada 8 ventanas (~10 s), transmite telemetría local de humedad y temperatura
if (ciclo >= 8)
  set ciclo 0
  mark 1
  areadsensor raw
  if (raw != "X")
    rdata raw tag sid hum
  else
    randb hum 65 92
  end
  randb temp 23 31
  data trama myid 1 hum temp
  send trama nexthop
  inc tx_count
  battery bat
  printfile TX_L1 myid nexthop hum bat tx_count
  delay 120
  mark 0
end
// Retorno a reposo para optimización del bloque de energía
delay 100
