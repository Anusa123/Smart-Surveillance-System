import create_data,surveillance,moving_object

def login():
    
    print("-"*7, "Login", "-"*7)
    username = input("Enter username: ")
    password = input("Enter password: ")

    if username == "admin" and password == "password":
        mainMenu()
    else:
        print("Wrong username or password!!")
        login()
    
def mainMenu():
    """
    Displays the main menu and prompts the user to select an option.

    Returns:
        None
    """
    print("-"*7, "Smart Surveillance System", "-"*7)
# Display the menu options.
    print("\n Select an option \n 1. Add Dataset \n 2. Start Surveilling \n 3. Motion Detection \n 4. Exit")
# Loop until the user selects a valid option
    while True:
        try:
            opt = int(input("\n Select an option: "))
           
            # If the user selects option 1, call the Wdataset() function.
            if opt == 1:
                Wdataset()
                break
            # If the user selects option 2, call the rec() function.
            elif opt == 2:
                rec()
                break
            #If the user selects option 3, call the movingObj() function
            elif opt == 3:
                movingObj()
                break
            elif opt == 4:
                exit()
            else:
                print("Invalid option")
                mainMenu()

        except ValueError:
                print("Invalid Choice. Enter 1 or 2 or 3 or 4 \n Try Again")
        exit()
def Wdataset():
     # Call the createD() function from the create_data module.
    create_data.createD()

    # Prompt the user to press any key to return to the main menu.
    key = input("Press any key to return to main menu: ")

    # Call the mainMenu() function.
    mainMenu()

def rec():
     # Call the surv() function from the surveillance module.
    surveillance.surv()

    # Prompt the user to press any key to return to the main menu.
    key = input("Press any key to return to main menu: ")

    # Call the mainMenu() function.
    mainMenu()

def movingObj():
     # Call the moving_Obj() function from the surveillance module.
    moving_object.moving_Obj()

    # Prompt the user to press any key to return to the main menu.
    key = input("Press any key to return to main menu: ")

    # Call the mainMenu() function.
    mainMenu()


# Call the login() function to start the program.
login()