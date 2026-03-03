from machine import Pin, mem32
from micropython import const
import time, random

# leds y buzzer
ledR = Pin(2, Pin.OUT)
ledV = Pin(4, Pin.OUT)
ledA = Pin(5, Pin.OUT)
buzzer = Pin(18, Pin.OUT)

# botones juego normal
btnR = Pin(32, Pin.IN, Pin.PULL_UP)
btnV = Pin(33, Pin.IN, Pin.PULL_UP)
btnA = Pin(25, Pin.IN, Pin.PULL_UP)
btnB = Pin(26, Pin.IN, Pin.PULL_UP)

# botones SIMON
btnSON = Pin(27, Pin.IN, Pin.PULL_UP)
btnSOFF = Pin(14, Pin.IN, Pin.PULL_UP)

botones = [btnR, btnV, btnA, btnB]

#registros
GPIO_OUT_REG = const(0x3FF44004)

def TODO_OFF():
    mem32[GPIO_OUT_REG] = 0

def ledR_ON():
    mem32[GPIO_OUT_REG] = 0b00000000000000000000000000000100

def ledV_ON():
    mem32[GPIO_OUT_REG] = 0b00000000000000000000000000010000

def ledA_ON():
    mem32[GPIO_OUT_REG] = 0b00000000000000000000000000100000

def buzzer_ON():
    mem32[GPIO_OUT_REG] = 0b00000000000001000000000000000000

#definicion de estimulos
def activar_estimulos(num):
    if num == 1:
        ledR_ON()
    elif num == 2:
        ledV_ON()
    elif num == 3:
        ledA_ON()
    elif num == 4:
        buzzer_ON()

#botones

modo_simon = False

def esperar_respuesta():
    global modo_simon
    inicio = time.ticks_ms()

    while True:

        if modo_simon:
            return None, None

        for i in range(4):
            if botones[i].value() == 0:
                #antirebote
                time.sleep(0.05)

                if botones[i].value() == 0:

                    #no continuar hasta que suelte
                    while botones[i].value() == 0:
                        pass

                    fin = time.ticks_ms()
                    tiempo = time.ticks_diff(fin, inicio)
                    return i + 1, tiempo

#interrupcion 
def activar_simon(pin):
    global modo_simon
    modo_simon = True

btnSON.irq(trigger=Pin.IRQ_FALLING, handler=activar_simon)

#modo simon

def jugar_simon():
    global modo_simon

    print("\n=== MODO SIMON DICE ===")
    print("Presiona BOTON NEGRO para salir")

    secuencia = []
    ronda = 0

    while True:

        # Salir manual
        if btnSOFF.value() == 0:
            print("Saliendo de Simon...")
            TODO_OFF()
            time.sleep(1)
            modo_simon = False
            return

        ronda += 1
        print("\nRonda", ronda)

        nuevo = random.randint(1,4)
        secuencia.append(nuevo)

        print("Mostrando secuencia...")

        for estimulo in secuencia:

            if btnSOFF.value() == 0:
                print("Saliendo de Simon...")
                TODO_OFF()
                modo_simon = False
                return

            activar_estimulos(estimulo)
            time.sleep(0.7)
            TODO_OFF()
            time.sleep(0.3)

        print("Repite la secuencia")

        for i in range(len(secuencia)):

            if btnSOFF.value() == 0:
                print("Saliendo de Simon...")
                TODO_OFF()
                modo_simon = False
                return

            boton, _ = esperar_respuesta()

            if boton is None:
                return

            if boton != secuencia[i]:
                print("Incorrecto!")
                print("Perdiste en la ronda", ronda)
                TODO_OFF()
                time.sleep(2)
                modo_simon = False   #se sale si se pierde
                return               

        print("Correcto! Pasas a la siguiente ronda")
        time.sleep(1)

#juego normal

while True:

    if modo_simon:
        modo_simon = False
        jugar_simon()
        continue

    print("\nSelecciona modo:")
    print("Rojo = 1 jugador")
    print("Verde = 2 jugadores")

    while True:

        if modo_simon:
            modo_simon = False
            jugar_simon()
            continue

        if btnR.value() == 0:
            jugadores = 1
            break
        elif btnV.value() == 0:
            jugadores = 2
            break

    time.sleep(0.5)

    while True:

        if modo_simon:
            modo_simon = False
            jugar_simon()
            continue

        try:
            rondas = int(input("¿Cuántas rondas quieres jugar? "))
            if rondas > 0:
                break
            else:
                print("Ingresa un número mayor que 0.")
        except:
            print("Entrada inválida. Escribe un número.")

    def jugar(nombre):
        global modo_simon

        print("\nTurno de", nombre)
        puntos = 0

        for ronda in range(rondas):

            if modo_simon:
                modo_simon = False
                jugar_simon()
                return None

            print("\nRonda", ronda + 1)
            TODO_OFF()
            time.sleep(random.randint(2, 5))

            estimulo = random.randint(1, 4)
            activar_estimulos(estimulo)

            if estimulo == 1:
                print("Reacciona al estímulo: LED ROJO")
            elif estimulo == 2:
                print("Reacciona al estímulo: LED VERDE")
            elif estimulo == 3:
                print("Reacciona al estímulo: LED AMARILLO")
            elif estimulo == 4:
                print("Reacciona al estímulo: BUZZER")

            boton_presionado, tiempo = esperar_respuesta()

            if boton_presionado is None:
                return None

            if boton_presionado == estimulo:
                puntos += 10
                print("✔ Correcto +10")
                print("Tiempo:", tiempo, "ms")
            else:
                puntos -= 5
                print("✖ Incorrecto -5")

            print("Puntaje:", puntos)
            TODO_OFF()
            time.sleep(1)

        return puntos

    if jugadores == 1:

        puntaje1 = jugar("Jugador 1")
        if puntaje1 is None:
            continue

        print("\nJuego terminado")
        print("Puntaje final:", puntaje1)

    else:

        puntaje1 = jugar("Jugador 1")
        if puntaje1 is None:
            continue

        time.sleep(2)

        puntaje2 = jugar("Jugador 2")
        if puntaje2 is None:
            continue

        print("\n--- RESULTADOS ---")
        print("Jugador 1:", puntaje1)
        print("Jugador 2:", puntaje2)

        if puntaje1 > puntaje2:
            print(" Gana Jugador 1")
        elif puntaje2 > puntaje1:
            print(" Gana Jugador 2")
        else:
            print(" Empate")

    print("\n¿Quieres volver a jugar?")
    print("Rojo = Sí")
    print("Verde = No")

    time.sleep(0.5)
    
#reinicio
    while True:

        if modo_simon:
            modo_simon = False
            jugar_simon()
            continue

        if btnR.value() == 0:
            print("Reiniciando...\n")
            time.sleep(1)
            break
        elif btnV.value() == 0:
            print("Fin del juego")
            TODO_OFF()
            raise SystemExit