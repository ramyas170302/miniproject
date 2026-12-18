
from getpass import getpass

from auth.authentication import create_manager_account


def main():

    print("\n================================")
    print("     MANAGER ACCOUNT SETUP")
    print("================================\n")

    # Get manager details
    name = input("Enter manager name: ").strip()

    email = input("Enter manager email: ").strip()

    # Password will remain hidden
    password = getpass("Create manager password: ")

    confirm_password = getpass("Confirm manager password: ")

    # Check password confirmation
    if password != confirm_password:

        print("\nError: Passwords do not match.")
        return

    # Create manager account
    success, message = create_manager_account(
        name=name,
        email=email,
        password=password
    )

    if success:

        print("\nSUCCESS!")
        print(message)
        print("Manager account is ready.")

    else:

        print("\nACCOUNT CREATION FAILED!")
        print(message)


if __name__ == "__main__":
    main()
