"""Small manual smoke checks. Run: python tests_smoke.py"""
from pdf_service import make_chunks, retrieve_chunks
from auth import hash_password, verify_password

def main():
    sample = [{"page_number": 1, "text": "Pakistan is a country in South Asia. Its capital is Islamabad."}]
    chunks = make_chunks(sample)
    assert chunks and chunks[0]["page_number"] == 1
    assert retrieve_chunks("capital Islamabad", chunks)
    hashed = hash_password("A-Strong-Password-123")
    assert verify_password("A-Strong-Password-123", hashed)
    assert not verify_password("wrong-password", hashed)
    print("Smoke checks passed.")

if __name__ == "__main__":
    main()
