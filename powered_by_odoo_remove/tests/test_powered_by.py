# License: LGPL-3
import re

from odoo.tests import HttpCase, tagged

# An anchor pointing at odoo.com, as used by the "Powered by Odoo" lines.
ODOO_LINK = re.compile(r'<a\s[^>]*href="https?://(?:www\.)?odoo\.com[^"]*"', re.I)


@tagged("post_install", "-at_install")
class TestPoweredByRemoved(HttpCase):
    def _assert_no_odoo_link(self, path):
        response = self.url_open(path)
        self.assertEqual(response.status_code, 200, path)
        self.assertNotRegex(response.text, ODOO_LINK, f"{path} still links to odoo.com")
        self.assertNotIn("o_brand_promotion", response.text, path)
        return response

    def test_login_page(self):
        self._assert_no_odoo_link("/web/login")

    def test_portal_my(self):
        self.env["res.users"].with_context(no_reset_password=True).create(
            {
                "name": "Portal Debrand",
                "login": "portal_debrand",
                "password": "portal_debrand",
                "group_ids": [(6, 0, [self.env.ref("base.group_portal").id])],
            }
        )
        self.authenticate("portal_debrand", "portal_debrand")
        response = self._assert_no_odoo_link("/my")
        self.assertIn("/my/account", response.text)  # really the portal home

    def test_website_front_page(self):
        module = self.env["ir.module.module"].search([("name", "=", "website")])
        if module.state != "installed":
            self.skipTest("website not installed")
        self._assert_no_odoo_link("/")

    def test_views_apply(self):
        """The three inherited views are active and still patch their parent."""
        for xmlid in (
            "powered_by_odoo_remove.remove_brand_promotion",
            "powered_by_odoo_remove.remove_powered_by_login",
            "powered_by_odoo_remove.remove_powered_by_portal",
        ):
            view = self.env.ref(xmlid)
            self.assertTrue(view.active, xmlid)
            self.assertTrue(view.inherit_id, xmlid)
