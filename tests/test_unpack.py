import struct
import unittest
import os
import zlib
from src.extra import extract_nkpack


class TestUnpack(unittest.TestCase):
    def setUp(self):
        self.test_dir = "test_unpack_dir"
        os.makedirs(self.test_dir, exist_ok=True)

    def tearDown(self):
        for filename in os.listdir(self.test_dir):
            file_path = os.path.join(self.test_dir, filename)
            os.remove(file_path)
        os.rmdir(self.test_dir)

    def test_extract_nkpack(self):
        # Create a mock nkpack file for testing
        nkpack_data = self.create_mock_nkpack()
        nkpack_file_path = os.path.join(self.test_dir, "test.nkpack")
        
        with open(nkpack_file_path, "wb") as f:
            f.write(nkpack_data)

        # Extract the nkpack file
        extract_nkpack(open(nkpack_file_path, "rb"), self.test_dir)

        # Check if the extracted file exists
        extracted_file_path = os.path.join(self.test_dir, "extracted_file.txt")
        self.assertTrue(os.path.exists(extracted_file_path))

        # Verify the content of the extracted file
        with open(extracted_file_path, "rb") as f:
            content = f.read()
            self.assertEqual(content, b"Hello, World!")

    def create_mock_nkpack(self):
        # Create a mock nkpack file data
        package_name = "mock_package"
        file_name = "extracted_file.txt"
        file_content = b"Hello, World!"
        compressed_data = zlib.compress(file_content)

        # Construct nkpack data
        nkpack_data = (
            b"NKNOEVL PACKAGE" +
            struct.pack("<I", len(package_name)) + package_name.encode() +
            struct.pack("<I", 1) +  # Number of files
            struct.pack("<I", len(file_name)) + file_name.encode() +
            struct.pack("<I", 0xFFFFFFFF) +  # Offset (mock)
            struct.pack("<I", len(compressed_data)) +
            struct.pack("<I", 0xFFFFFFFF) +  # Size (mock)
            compressed_data
        )
        return nkpack_data


if __name__ == "__main__":
    unittest.main()