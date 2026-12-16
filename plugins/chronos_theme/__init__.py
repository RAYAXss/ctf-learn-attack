"""Plugin CHRONOS : sert les fichiers du thème (CSS, JS, polices) sous
/plugins/chronos_theme/assets/. Le thème « core » de CTFd reste intact ; la
config « theme_header » (écrite par seed_ctfd.py) se contente de pointer vers
ces fichiers. Tout est local : aucune police ni image distante.
"""

from CTFd.plugins import register_plugin_assets_directory


def load(app):
    register_plugin_assets_directory(app, base_path="/plugins/chronos_theme/assets/")
