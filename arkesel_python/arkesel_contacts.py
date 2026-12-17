"""0.1-style contacts class, kept so existing code keeps working.

New code should use :class:`arkesel_python.ArkeselClient`.
"""

from ._legacy import _LegacyBase


class Contacts(_LegacyBase):

    def create_contact_group(self, group_name):
        return self._post("/api/v2/contacts/groups",
                          {"group_name": group_name})

    def add_contact_to_group(self, group_name, contacts):
        return self._post("/api/v2/contacts",
                          {"group_name": group_name, "contacts": contacts})
