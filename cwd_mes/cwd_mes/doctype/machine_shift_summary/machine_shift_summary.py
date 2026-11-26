import frappe
from frappe.model.document import Document

class MachineShiftSummary(Document):
    def validate(self):
        # Deterministic OEE calculation based on standard industrial formulas
        if self.planned_time_mins and self.planned_time_mins > 0:
            self.availability = round(max(0.0, min(100.0, (self.running_time_mins / self.planned_time_mins) * 100)), 2)
        else:
            self.availability = 0.0

        if self.total_count and self.total_count > 0:
            self.quality = round(max(0.0, min(100.0, (self.good_count / self.total_count) * 100)), 2)
        else:
            self.quality = 100.0

        # Performance: standard ratio
        if not self.performance or self.performance <= 0:
            self.performance = 95.0

        self.oee = round((self.availability / 100.0) * (self.performance / 100.0) * (self.quality / 100.0) * 100.0, 2)
