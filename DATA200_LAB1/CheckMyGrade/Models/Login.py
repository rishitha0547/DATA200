import csv
import os
from cryptography.fernet import Fernet

# --- File path and headers ---
FILE_LOGIN = "data/login.csv"
HEADERS = ["email_id", "password", "role"]

# Create/load encryption key for reversible encryption
KEY_FILE = "data/secret.key"

def get_key():
    """Generate or load a symmetric encryption key for Fernet."""
    os.makedirs(os.path.dirname(KEY_FILE), exist_ok=True)
    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
    else:
        with open(KEY_FILE, "rb") as f:
            key = f.read()
    return key

FERNET = Fernet(get_key())


# =========================
#  ENCRYPT / DECRYPT UTILITIES
# =========================
def encrypt_password(password: str) -> str:
    """Encrypt password using Fernet symmetric key."""
    token = FERNET.encrypt(password.encode())
    return token.decode()

def decrypt_password(token: str) -> str:
    """Decrypt encrypted password string."""
    try:
        return FERNET.decrypt(token.encode()).decode()
    except Exception:
        return ""


# =========================
#  DATA MODEL
# =========================
class LoginUser:
    """Represents a single user with email, encrypted password, and role."""
    def __init__(self, email_id, password, role="student"):
        if not email_id.strip():
            raise ValueError("email_id cannot be empty")
        self.email_id = email_id.strip().lower()
        self.password = password.strip()
        self.role = role.strip().lower() or "student"


# =========================
#  LINKED LIST NODES
# =========================
class LoginNode:
    """Node wrapper for linked list."""
    def __init__(self, user: LoginUser):
        self.user = user
        self.next = None


# =========================
#  LINKED LIST
# =========================
class LoginLinkedList:
    """Linked list to manage login users with encryption support."""
    def __init__(self):
        self.head = None

    # ------------------------
    # BASIC LIST OPS
    # ------------------------
    def append(self, user: LoginUser):
        """Append a new user if unique."""
        if not self.head:
            self.head = LoginNode(user)
            return True
        curr = self.head
        while curr.next:
            if curr.user.email_id == user.email_id:
                print("User already exists.")
                return False
            curr = curr.next
        if curr.user.email_id == user.email_id:
            print("User already exists.")
            return False
        curr.next = LoginNode(user)
        return True

    def search(self, email_id):
        """Find a user by email_id."""
        email_id = email_id.strip().lower()
        curr = self.head
        while curr:
            if curr.user.email_id == email_id:
                return curr.user
            curr = curr.next
        return None

    def to_list(self):
        """Convert to Python list."""
        users = []
        curr = self.head
        while curr:
            users.append(curr.user)
            curr = curr.next
        return users

    def print_table(self, snapshot=None):
        items = snapshot if snapshot is not None else self.to_list()
        if not items:
            print("(No login users)\n")
            return

        email_w = max(40, max(len(u.email_id) for u in items))
        role_w = max(8, max(len(getattr(u, "role", "")) for u in items))
        hash_label = "Password (encrypted, truncated)"
        hash_w = max(len(hash_label), 42)

        line = "-" * (email_w + role_w + hash_w)
        print(line)
        print(f"{'Email':<{email_w}}{'Role':<{role_w}}{hash_label:<{hash_w}}")
        print(line)
        for u in items:
            ph = getattr(u, "password", "")
            trunc = (ph[:hash_w - 3] + "...") if len(ph) > hash_w else ph
            print(f"{u.email_id:<{email_w}}{getattr(u, 'role', ''): <{role_w}}{trunc:<{hash_w}}")
        print(line)
        print(f"Total: {len(items)}\n")

    # ------------------------
    # FILE I/O
    # ------------------------
    @staticmethod
    def ensure_csv():
        """Ensure login.csv exists."""
        os.makedirs(os.path.dirname(FILE_LOGIN), exist_ok=True)
        if not os.path.exists(FILE_LOGIN):
            with open(FILE_LOGIN, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(HEADERS)

    @classmethod
    def load_all(cls):
        """Load all users from CSV."""
        cls.ensure_csv()
        inst = cls()
        with open(FILE_LOGIN, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row or not (row.get("email_id") or "").strip():
                    continue
                user = LoginUser(
                    row["email_id"].strip().lower(),
                    (row.get("password") or "").strip(),
                    (row.get("role") or "student").strip()
                )
                inst.append(user)
        return inst

    def save_all(self):
        """Save all users to CSV."""
        with open(FILE_LOGIN, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=HEADERS)
            writer.writeheader()
            for u in self.to_list():
                writer.writerow({
                    "email_id": u.email_id,
                    "password": u.password,
                    "role": u.role
                })

    # ------------------------
    # USER ACTIONS
    # ------------------------
    def register(self, email_id, password, role="student"):
        """Register a new user with encrypted password and role."""
        if self.search(email_id):
            print("User already exists.")
            return False
        encrypted_pw = encrypt_password(password)
        user = LoginUser(email_id, encrypted_pw, role)
        self.append(user)
        self.save_all()
        print("User registered successfully.")
        return True

    def login(self, email_id, password):
        """Login by decrypting and comparing stored password."""
        user = self.search(email_id)
        if not user:
            print("User not found.")
            return False
        if decrypt_password(user.password) == password:
            print(f"Login successful! (Role: {user.role})")
            return True
        print("Incorrect password.")
        return False

    def change_password(self, email_id, old_password, new_password):
        """Change password after verifying old one."""
        email_id = email_id.strip().lower()
        curr = self.head
        while curr:
            if curr.user.email_id == email_id:
                if decrypt_password(curr.user.password) == old_password:
                    curr.user.password = encrypt_password(new_password)
                    self.save_all()
                    print("Password changed successfully.")
                    return True
                else:
                    print("Old password does not match.")
                    return False
            curr = curr.next
        print("User not found.")
        return False

    def logout(self, email_id):
        """Simple logout message."""
        print(f"{email_id} logged out successfully.")
        return True



if __name__ == "__main__":
    users = LoginLinkedList.load_all()

