import os

from models.common import ConversionError
from .operation_factory import OperationFactory


class Controller:
    def __init__(self, view):
        self.view = view
        self.operations = {name: OperationFactory.create(name) for name in OperationFactory.names()}
        view.bind_controller(self)
        view.set_operations(list(self.operations))
        self.on_operation_changed()

    # ---- events coming from the view
    def on_operation_changed(self):
        self.view.show_operation(self.operations[self.view.get_operation()])

    def on_add_files(self):
        op = self.operations[self.view.get_operation()]
        paths = self.view.ask_files(op.filetypes)
        if paths:
            self.view.add_files(paths)

    def on_run(self):
        op = self.operations[self.view.get_operation()]
        files = self.view.get_files()
        if len(files) < op.min_files:
            self.view.show_error(f"Please add at least {op.min_files} file(s) first.")
            return
        out_dir = self.view.get_output_dir() or os.path.dirname(files[0])
        self.view.set_status("Working...")
        try:
            outputs = self.run_operation(op.name, files, self.view.get_option(), out_dir)
        except ConversionError as e:
            self.view.set_status("Failed.")
            self.view.show_error(str(e))
        except Exception as e:
            self.view.set_status("Failed.")
            self.view.show_error(f"Unexpected error: {e}")
        else:
            self.view.set_status(f"Done - {len(outputs)} file(s) created.")
            self.view.show_done(outputs)

    # ---- the actual work (no GUI involved, so it is easy to test)
    def run_operation(self, name, files, option, out_dir):
        return self.operations[name].run(files, option, out_dir)
