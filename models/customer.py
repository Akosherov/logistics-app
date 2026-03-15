class Customer:
    def __init__(self, name: str, email: str):
        self.name = name
        self.email = email

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value: str):
        if not value or not value.strip():
            raise ValueError("Name cannot be empty")

        self._name = value.strip().title()

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value: str):
        if "@" not in value:
            raise ValueError("Customer email should include special symbol '@'.")

        self._email = value

    def __str__(self):
        return f"#Customer name: {self.name}\n" f"#Customer email: {self.email}"
