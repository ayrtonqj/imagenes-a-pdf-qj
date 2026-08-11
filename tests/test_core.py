import unittest
import os
import shutil
import tempfile
from pathlib import Path
from PIL import Image

from core.file_handler import is_image, is_archive, scan_directory, collect_from_sources
from core.pdf_generator import generate_pdf, get_unique_filepath
from core.queue_manager import QueueManager, QueueTask
from core.settings_manager import load_user_config, save_user_config, get_default_output_dir


class TestCoreServices(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp(prefix="img2pdf_test_")
        # Crear 2 imágenes de prueba
        self.img1_path = os.path.join(self.test_dir, "img1.png")
        self.img2_path = os.path.join(self.test_dir, "img2.jpg")

        img1 = Image.new("RGB", (200, 300), color="red")
        img1.save(self.img1_path)

        img2 = Image.new("RGB", (400, 300), color="blue")
        img2.save(self.img2_path)

    def tearDown(self):
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_file_handler_helpers(self):
        self.assertTrue(is_image("photo.jpg"))
        self.assertTrue(is_image("photo.PNG"))
        self.assertFalse(is_image("document.txt"))

        self.assertTrue(is_archive("data.zip"))
        self.assertTrue(is_archive("data.rar"))
        self.assertFalse(is_archive("data.pdf"))

    def test_scan_directory(self):
        res = scan_directory(self.test_dir)
        self.assertEqual(len(res["images"]), 2)
        self.assertEqual(len(res["archives"]), 0)

    def test_collect_from_sources(self):
        images, temp_dirs = collect_from_sources([self.test_dir])
        self.assertEqual(len(images), 2)
        for td in temp_dirs:
            shutil.rmtree(td, ignore_errors=True)

    def test_get_unique_filepath(self):
        target = os.path.join(self.test_dir, "test.pdf")
        # Si no existe, devuelve la misma ruta
        self.assertEqual(get_unique_filepath(target), target)

        # Crear el archivo e intentar de nuevo
        with open(target, "w") as f:
            f.write("dummy")

        candidate = get_unique_filepath(target)
        self.assertTrue(candidate.endswith("test_1.pdf"))

    def test_pdf_generation(self):
        output_pdf = os.path.join(self.test_dir, "output_test.pdf")
        saved = generate_pdf(
            image_paths=[self.img1_path, self.img2_path],
            output_path=output_pdf,
            page_size="A4",
            orientation="Portrait",
            quality=90
        )
        self.assertTrue(os.path.exists(saved))
        self.assertGreater(os.path.getsize(saved), 0)

    def test_queue_manager(self):
        qm = QueueManager()
        task = QueueTask(
            name="TestTask",
            sources=[self.test_dir],
            output_dir=self.test_dir,
            page_size="A4"
        )
        qm.add_task(task)
        self.assertEqual(len(qm.tasks), 1)
        self.assertEqual(qm.tasks[0].name, "TestTask")

        qm.remove_task(task.id)
        self.assertEqual(len(qm.tasks), 0)

    def test_settings_manager(self):
        config = load_user_config()
        self.assertIn("PAGE_SIZE", config)

        original_val = config.get("QUALITY", 95)
        config["QUALITY"] = 88
        save_user_config(config)

        reloaded = load_user_config()
        self.assertEqual(reloaded["QUALITY"], 88)

        # Restaurar
        config["QUALITY"] = original_val
        save_user_config(config)


if __name__ == "__main__":
    unittest.main()
