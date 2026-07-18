import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Fixture untuk menyiapkan database sebelum pengujian dan membersihkannya setelah selesai."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Fixture untuk mendapatkan koneksi database dan menutupnya setelah pengujian."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Menguji pembuatan database dan tabel pengguna."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "Tabel 'users' harus ada dalam database."

def test_add_new_user(setup_database, connection):
    """Menguji penambahan pengguna baru."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Pengguna harus ditambahkan ke database."

def test_authenticate_user(setup_database):
    """Menguji autentikasi pengguna yang ada."""
    add_user('authuser', 'authuser@example.com', 'password123')
    assert authenticate_user('authuser', 'password123') == True, "Autentikasi pengguna harus berhasil."

def test_add_duplicate_user(setup_database):
    """Menguji percobaan menambahkan pengguna dengan nama pengguna yang sudah ada."""
    add_user('duplicateuser', 'duplicateuser@example.com', 'password123')
    with pytest.raises(ValueError):
        add_user('duplicateuser', 'duplicateuser2@example.com', 'password456')

def test_authenticate_nonexistent_user(setup_database):
    """Menguji autentikasi pengguna yang tidak ada."""
    assert authenticate_user('nonexistent', 'password123') == False, "Autentikasi pengguna yang tidak ada harus gagal."

def test_authenticate_wrong_password(setup_database):
    """Menguji autentikasi dengan kata sandi yang salah."""
    add_user('wrongpassworduser', 'wrongpassworduser@example.com', 'correctpassword')
    assert authenticate_user('wrongpassworduser', 'wrongpassword') == False, "Autentikasi dengan kata sandi yang salah harus gagal."

def test_display_users(setup_database, connection):
    """Menguji tampilan yang benar dari daftar pengguna."""
    add_user('displayuser1', 'displayuser1@example.com', 'password123')
    add_user('displayuser2', 'displayuser2@example.com', 'password456')
    users = display_users()
    assert len(users) == 2 and 'displayuser1' in users and 'displayuser2' in users, "Harus menampilkan dua pengguna."

