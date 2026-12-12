// =========================================================================
// SCRIPT: mote_relay_2.csc (Nodos Relays Intermedios Capa 2 - IDs 5, 6 y 7)
// Distancia al Gateway: ~785 m | Función: Sensado local + Reenvío Capa 3->1
// =========================================================================
atget id myid
if (myid == 5)
  set nexthop 2
end
if (myid == 6)
  set nexthop 3
end
if (myid == 7)
  set nexthop 4
end
set ciclo 0
set tx_count 0
loop
// Ventana de escucha para reenvío de paquetes provenientes de Capa 3 (1500 ms)
receive pkt 1500
if (pkt != "")
  rdata pkt origen saltos hum temp
  inc saltos
  data fwd origen saltos hum temp
  mark 1
  send fwd nexthop
  delay 150
  mark 0
end
inc ciclo
// Cada 6 ventanas (~10 s), adquiere su propia medición microclimática
if (ciclo >= 6)
  set ciclo 0
  mark 1
  areadsensor raw
  if (raw != "X")
    rdata raw tag sid hum
  else
    randb hum 70 95
  end
  randb temp 22 30
  data trama myid 1 hum temp
  send trama nexthop
  inc tx_count
  battery bat
  printfile TX_L2 myid nexthop hum bat tx_count
  delay 150
  mark 0
end
// Periodo de reposo corto para ahorro energético (Duty Cycling)
delay 150
