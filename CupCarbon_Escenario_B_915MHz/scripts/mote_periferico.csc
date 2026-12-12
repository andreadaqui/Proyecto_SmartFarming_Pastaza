// =========================================================================
// SCRIPT: mote_periferico.csc (Nodos Periféricos Capa 3 - IDs 8 y 9)
// Distancia al Gateway: ~1.20 km | Enrutamiento: Multi-salto (hacia Capa 2)
// Rutina: Duty Cycling (Activo -> Sensado -> Tx -> Sleep profundo)
// =========================================================================
atget id myid
// Definir siguiente salto (Next-Hop) hacia Capa 2 según ID de nodo
if (myid == 8)
  set nexthop 5
else
  set nexthop 7
end
set tx_count 0
loop
// 1. FASE ACTIVA: Despertar del microcontrolador y adquisición de sensor
mark 1
// Lectura analógica nativa del sensor (en SenScript: areadsensor)
areadsensor raw
if (raw != "X")
  rdata raw tag sid hum
else
  // Simulación microclimática Pastaza: Humedad del suelo entre 68% y 94%
  randb hum 68 94
end
// Simulación de temperatura ambiente amazónica (22 C a 31 C)
randb temp 22 31
// 2. ENCAPSULAMIENTO Y TRANSMISIÓN MULTI-SALTO
// Formato trama: ID_ORIGEN#CONTADOR_SALTOS#HUMEDAD#TEMPERATURA
data trama myid 1 hum temp
send trama nexthop
inc tx_count
battery bat
printfile TX_L3 myid nexthop hum bat tx_count
delay 200
// 3. FASE DE SUSPENSIÓN (SLEEP / DUTY CYCLING < 2.5%)
// Apaga indicador activo y entra en reposo de 9800 ms (ciclo total = 10 s)
mark 0
delay 9800
