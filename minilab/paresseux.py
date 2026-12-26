"""Chargement différé des parties de scipy : elles ne sont lues qu'au premier calcul qui en a besoin,
ce qui allège MiniLab au démarrage."""
import importlib


class Differe:
    def __init__(self, module):
        self._module = module

    def __getattr__(self, nom):
        module = self._module

        def appel(*args, **options):
            return getattr(importlib.import_module(module), nom)(*args, **options)
        return appel


linalg = Differe("scipy.linalg")
special = Differe("scipy.special")

if False:                                    # pour que les futurs installateurs embarquent bien ces modules
    import scipy.linalg
    import scipy.special
