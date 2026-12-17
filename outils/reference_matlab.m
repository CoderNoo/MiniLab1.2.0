% Référence Matlab pour MiniLab.
% Mode d'emploi : mettez ce fichier et cas_matlab.txt dans le même dossier, ouvrez ce dossier dans Matlab
% (ou dans MATLAB Online), tapez  reference_matlab  puis renvoyez le fichier reference_matlab_sortie.txt.
% Rien n'est envoyé nulle part : le script lit cas_matlab.txt et écrit un fichier texte local.
function reference_matlab
    fid = fopen('cas_matlab.txt', 'r', 'n', 'UTF-8');
    if fid < 0, error('cas_matlab.txt est introuvable : placez-le dans le dossier courant.'); end
    cas = {};
    while true
        l = fgetl(fid);
        if ~ischar(l), break; end
        if ~isempty(strtrim(l)) && l(1) ~= '#', cas{end+1} = l; end %#ok<AGROW>
    end
    fclose(fid);
    out = fopen('reference_matlab_sortie.txt', 'w', 'n', 'UTF-8');
    fprintf(out, '@@@ version | %s | %s\n\n', version, computer);
    for k = 1:numel(cas)
        fprintf(out, '@@@ %d | %s\n%s\n', k, cas{k}, lance(strrep(cas{k}, ' ;; ', newline)));
    end
    fclose(out);
    format short; format loose; close all
    disp(['Terminé : ' num2str(numel(cas)) ' cas écrits dans reference_matlab_sortie.txt']);
end

function txt = lance(code__)
    format short; format loose;
    try
        txt = evalc(code__);
    catch ME
        txt = ['ERREUR: ' ME.message newline];
    end
    format short; format loose;
end
