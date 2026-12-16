"""Plugin CHRONOS : connecte automatiquement tout visiteur non authentifie sur
le compte partage "joueur", pour que l'instance locale reste utilisable sans
jamais montrer d'ecran de login/inscription (voir README : outil d'entrainement
100% local, pas un CTF public multi-joueurs).

Reste un vrai plugin CTFd (dossier sous CTFd/plugins/, charge par
CTFd.plugins.init_plugins) : aucun fichier du coeur de CTFd n'est modifie. Si
le compte "joueur" est supprime ou renomme, ce plugin redevient un no-op et le
login normal reprend la main.
"""

from CTFd.models import Users
from CTFd.utils.security.auth import login_user
from CTFd.utils.user import authed

GUEST_USERNAME = "joueur"


def load(app):
    @app.before_request
    def chronos_autologin():
        if authed():
            return
        user = Users.query.filter_by(name=GUEST_USERNAME).first()
        if user is None:
            return
        login_user(user)
