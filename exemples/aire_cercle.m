function a = aire_cercle(r)
% Appel depuis la fenêtre de commande :  aire_cercle(3)
    if r < 0
        error('Le rayon doit être positif (reçu : %g).', r);
    end
    a = pi * r.^2;
end
