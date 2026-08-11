import unittest
import os
import tempfile
from PIL import Image
import customtkinter as ctk
from app import ImageToPDFApp
from ui.dialogs import open_settings_window, open_about_window
from ui.preview_panel import PreviewPanel


class TestUIInitialization(unittest.TestCase):
    def setUp(self):
        self.root = ctk.CTk()
        self.root.withdraw()  # Ocultar la ventana gráfica en ejecuciones headless
        self.test_img_path = tempfile.mktemp(suffix=".png")
        img = Image.new("RGB", (100, 100), color="blue")
        img.save(self.test_img_path)

    def tearDown(self):
        try:
            if os.path.exists(self.test_img_path):
                os.remove(self.test_img_path)
            self.root.update_idletasks()
            self.root.destroy()
        except Exception:
            pass

    def test_app_instantiation(self):
        app = ImageToPDFApp(self.root)
        self.assertIsNotNone(app)
        self.assertEqual(len(app.files), 0)
        self.assertEqual(app.output_var.get(), app.output_dir_default)
        self.assertTrue(hasattr(app, "header_bar"))
        self.assertTrue(hasattr(app, "controls_panel"))
        self.assertTrue(hasattr(app, "status_bar"))

    def test_settings_and_about_windows(self):
        app = ImageToPDFApp(self.root)
        open_settings_window(app)
        open_about_window(app)

    def test_preview_panel_page_sizes(self):
        panel = PreviewPanel(self.root)
        panel.show_image(self.test_img_path)

        # Probar en todos los tamaños de página para asegurar que final_img se asigna sin errores
        for size in ["A4", "Letter", "Legal", "Original"]:
            for ori in ["Portrait", "Landscape"]:
                panel.set_config(size, ori)


if __name__ == "__main__":
    unittest.main()
