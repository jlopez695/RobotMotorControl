from machine import Pin, PWM

# Define pins for motor pairs A and B (can be any GPIO pin)
MOTOR_A_PIN = 17
MOTOR_B_PIN = 16

# Define direction control pins for motor pairs A and B (can be any GPIO pin)
MOTOR_A_DIR_PIN = 14
MOTOR_B_DIR_PIN = 15

# Sleep pin necessary for prototype controller
SLEEP_PIN = 18

# PWM frequency Hz (can be any)
PWM_FREQ = 1000

# Global variables to store the PWM instances for both motor pairs
pwm_A = None
pwm_B = None

# Cache direction control pins
dir_A = Pin(MOTOR_A_DIR_PIN, Pin.OUT)
dir_B = Pin(MOTOR_B_DIR_PIN, Pin.OUT)


def control_motor(motor, direction, duty_factor):
    # Use global variables to keep track of PWM instances for motor pairs A and B
    global pwm_A, pwm_B
    if motor == "A":
        # Initialize PWM for motor pair A if not already initialized
        if pwm_A is None:
            pwm_A = PWM(Pin(MOTOR_A_PIN))
            pwm_A.freq(PWM_FREQ)
            pwm_A.duty_u16(0)
        # Use cached direction control pin for motor pair A
        dir_pin = dir_A
        pwm = pwm_A
    elif motor == "B":
        # Initialize PWM for motor pair B if not already initialized
        if pwm_B is None:
            pwm_B = PWM(Pin(MOTOR_B_PIN))
            pwm_B.freq(PWM_FREQ)
            pwm_B.duty_u16(0)
        # Use cached direction control pin for motor pair B
        dir_pin = dir_B
        pwm = pwm_B
    else:
        print("Invalid motor selection. Choose 'A' or 'B'.")
        return

    if direction == "forward":
        # Set direction to forward
        dir_pin.value(1)
    elif direction == "reverse":
        # Set direction to reverse
        dir_pin.value(0)
    else:
        print("Invalid direction. Choose 'forward' or 'reverse'.")
        return

    # Convert duty factor (0-100%) to the range (0-65535) for PWM and set the duty cycle
    pwm.duty_u16(round(max(0, min(100, duty_factor)) * 65535 / 100))


def stop_motor(motor):
    global pwm_A, pwm_B
    if motor == "A" and pwm_A:
        pwm_A.duty_u16(0)
    elif motor == "B" and pwm_B:
        pwm_B.duty_u16(0)
    else:
        print(f"Motor {motor} has not been controlled yet or invalid motor selection.")


def stop_all_motors():
    global pwm_A, pwm_B
    if pwm_A:
        pwm_A.duty_u16(0)
    if pwm_B:
        pwm_B.duty_u16(0)


def get_motor_selection():
    while True:
        motor = input("Enter motor (A or B): ").upper()
        if motor in ["A", "B"]:
            return motor
        print("Invalid motor selection. Choose 'A' or 'B'.")


def get_direction():
    while True:
        direction = input("Enter direction (forward or reverse): ").lower()
        if direction in ["forward", "reverse"]:
            return direction
        print("Invalid direction. Choose 'forward' or 'reverse'.")


def get_duty_factor():
    while True:
        try:
            duty_factor = int(input("Enter duty factor (0 to 100): "))
            if 0 <= duty_factor <= 100:
                return duty_factor
            print("Duty factor must be between 0 and 100.")
        except ValueError:
            print("Invalid input. Please enter an integer between 0 and 100.")


def main():
    # Main loop for user input and testing
    sleep_pin = Pin(SLEEP_PIN, Pin.OUT)
    sleep_pin.value(1)  # Enable the sleep pin

    try:
        while True:
            command = input("Enter command (control, stop, stop_all, exit): ").lower()
            if command == "control":
                motor = get_motor_selection()
                direction = get_direction()
                duty_factor = get_duty_factor()
                control_motor(motor, direction, duty_factor)
                print(f"Motor {motor} set to move {direction} with duty factor {duty_factor}.")
            elif command == "stop":
                motor = get_motor_selection()
                stop_motor(motor)
                print(f"Motor {motor} stopped.")
            elif command == "stop_all":
                stop_all_motors()
                print("All motors stopped.")
            elif command == "exit": # Path purely for quitting testing environment
                print("Exiting program.")
                break
            else:
                print("Invalid command. Choose 'control', 'stop', 'stop_all', or 'exit'.")
    except KeyboardInterrupt:
        print("Interrupted. Exiting.")
    finally:
        stop_all_motors()
        if pwm_A:
            pwm_A.deinit()
        if pwm_B:
            pwm_B.deinit()
        sleep_pin.value(0)


if __name__ == "__main__":
    main()
