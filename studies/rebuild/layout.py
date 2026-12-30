"""Rigid districts of XCIII-Walls. Collection names are stable across scene links."""
import re

# E estate, H hotel, N notary, P church and bridge, F fixed, X reserve, T edited.
BLOCKS = (
    'Scene Collection',  # 0
    '99 · Отключённые по референсам фраг',  # 1
    '01 · Étude • tableau.001',  # 2
    '29 · Étude • rue',  # 3
    '05 · Étude • portier • platine',  # 4
    '33 · Étude • nécessaire',  # 5
    '13 · Étage • Tuyaux',  # 6
    '10 · Érable • Écorce',  # 7
    '62 · XXV • 08 • Groom',  # 8
    '60 · XX • Volant • fixe',  # 9
    '61 · XX · 04 · Érable • feuilles',  # 10
    '58 · XVII-Q 04 · Corbeille de quai',  # 11
    '56 · XVII 13 · Guéridon • marqueterie ',  # 12
    '55 · XV 04 · Passerelle • seuil et bor',  # 13
    '54 · XIV 08 · Quai • perron et accès a',  # 14
    '53 · XII 01 · Vestiaire • cloison et c',  # 15
    '52 · XI 02 · Hôtel • main courante et ',  # 16
    '51 · X 27 · Grand-Rue • ramilles de la',  # 17
    '11 · Wind 32',  # 18
    '36 · Voiture • Ébène',  # 19
    '12 · Vagon du col • vitrines • support',  # 20
    '39 · Usinage • réception',  # 21
    '23 · Tribune • étain',  # 22
    '26 · Tribune • sous-couche du parvis',  # 23
    '15 · Tilleuls',  # 24
    '47 · Sortie • Выезд • тёмный гранит',  # 25
    '07 · Seuil',  # 26
    '31 · Sapins • vallée.993',  # 27
    '22 · Sacristie • tapis',  # 28
    '06 · Réverbères doubles',  # 29
    '32 · Réverbère • 61.007',  # 30
    '08 · Rivière • relief',  # 31
    '04 · Retour • Ruelle gauche',  # 32
    '48 · Relief • voie ferrée',  # 33
    '35 · Pupitre • relief',  # 34
    '24 · Pont • végétation des rives',  # 35
    '37 · Pont arrière • émail',  # 36
    '19 · Parquet',  # 37
    '09 · Parc • mur',  # 38
    '17 · Manoir • échelle • tuyauterie',  # 39
    '02 · Hôtel • retour',  # 40
    '18 · Halle • échelle à crinoline',  # 41
    '03 · H8 52-54',  # 42
    '20 · Grenier • VIII',  # 43
    '34 · Force • maçonnerie',  # 44
    '25 · Dépôt • passerelle',  # 45
    '27 · Crypte • suspension',  # 46
    '14 · Cour • Vigie',  # 47
    '16 · Chambre • Écritoire',  # 48
    '21 · Bois • VIII',  # 49
    '28 · Barrage • vanne en bois',  # 50
    '50 · 21 · Salon • Églantines',  # 51
    '02 · Ракурсы',  # 52
    '03 · Восстановлено по кадрам',  # 53
    '04 · Ворота закрыты · 061',  # 54
    '05 · Ворота приоткрыты · 185',  # 55
    '04 · Échelle · 184',  # 56
    '06 · Прочие ракурсы · требуют сверк',  # 57
    '07 · Рабочее освещение для сверки',  # 58
    '08 · Подъём к церкви · 179',  # 59
    '09 · Каменные дорожки · 157–182',  # 60
    '10 · Склоны и русло · 88–91, 148–150',  # 61
    '05 · Проход · 186',  # 62
    '11 · Хвойные деревья',  # 63
    '12 · Плитка за створками · 186',  # 64
    '11 · Хребет за колокольней · 179',  # 65
    '12 · XXXVII · Детали города',  # 66
    'XXXIX · Восточный марш',  # 67
    'XL · Восточный перрон',  # 68
    'XLIV · Поворот лестницы',  # 69
    'XLV · Заводной механизм',  # 70
    '128 · LXXXIII · Moulin de la rivière',  # 71
    '129 · LXXXIV · Entrée du pont',  # 72
    'AUDIT_XXVII_CONTINUITY_STAGE4',  # 73
)

def serial(name):
    return int(name.rsplit('.', 1)[1]) if re.search(r'\.\d+$', name) else 0


def district(i, n, x, y):
    starts = n.startswith
    if i == 0:
        return 'F' if n == 'Свет долины' else 'E'
    if i in (1, 8, 49, 50, 61):
        return 'F'
    if i in (4, 5):
        return 'N'
    if i in (6, 15, 16, 40, 42, 48):
        return 'H'
    if i in (22, 23, 28, 29, 46, 59, 65):
        return 'P'
    if i == 2:
        if starts(('Sol', 'Canal • assise de prairie', 'Grand-Rue', 'Trottoir', 'Chemin')):
            return 'T'
        if starts(('Étude',)):
            return 'N'
        if starts(('Caveau', 'Crypte', 'Couverture', 'Sacristie', 'Canal •')):
            return 'P'
        if starts(('Retour • Parvis', 'Retour • Aile', 'Hôtel', 'Plafond', 'Palier')):
            return 'H'
        if starts(('Allée', 'Bordure')):
            link = serial(n) // (2 if starts('Bordure') else 1)
            return {0:'H', 3:'N', 4:'P', 5:'X', 6:'X', 7:'X', 8:'X', 9:'X', 18:'X'}.get(link, 'E')
        if starts('Retour • Ateliers'):
            return 'E'
        if starts('Retour • Pignon'):
            return 'X'
        if starts(('Quai', 'Retour • Quai', 'Canal', 'Manoir', 'Plateforme', 'Ligne', 'Force', 'Bureau')):
            return 'E'
        return 'F'
    if i == 3:
        if starts('Étude'):
            return 'N'
        if starts(('Chambre', 'Grand hôtel', 'Hôtel', 'H8')):
            return 'H'
        if starts(('Vantaux', 'Tribune', 'Sacristie', 'Grille', 'Chapelle', 'Caveau', 'Ascenseur')):
            return 'P'
        return 'E'
    if i in (12, 13, 14, 17):
        if starts('Ergots'):
            return 'E'
        j = int(n.split()[1])
        if i == 12:
            return {1:'F', 2:'F', 3:'H', 5:'H', 8:'P'}.get(j, 'E')
        if i == 13:
            return {1:'X', 2:'T'}.get(j, 'E')
        if i == 14:
            return {3:'H', 4:'H', 5:'P', 7:'F', 8:'X'}.get(j, 'E')
        return 'P' if j == 27 else 'E' if j >= 10 else 'H' if j >= 5 else 'F'
    if i == 27:
        if n in ('Sapins • vallée.219', 'Sapins • vallée.189'):
            return 'X'
        if starts(('Sapins • rive', 'Lisière', 'Crête')) or (y > 58 and x > 42 and y < 140):
            return 'F'
        if x > 45 and -35 <= y <= 40:
            return 'P'
        return 'E'
    if i == 30:
        if starts('Réverbère'):
            return 'P' if x > 0 else 'F'
        if starts('Reprise'):
            return 'X'
        if starts('Pavage'):
            return 'P' if serial(n) >= 39 else 'T' if serial(n) >= 18 else 'F'
        if starts(('Chambre', 'Hôtel')):
            return 'H'
        if starts('Enceinte') and serial(n) < 20:
            return 'E'
        return 'P'
    if i == 32:
        if starts(('Grand-Rue • Virage • ateliers', 'LXXIX')):
            return 'E'
        if starts('Grand-Rue • Virage'):
            return 'X'
        if starts('H8'):
            return 'T'
        return 'F'
    if i == 33:
        if starts('Relief • retours de toiture'):
            return 'X'
        if starts(('Relief • pont et berges', 'Relief • lisières')):
            return 'T'
        if starts('Relief • moraine'):
            return 'F'
        return 'E'
    if i == 35:
        if n in ('Pont • végétation des rives | bordPont', 'Pont • canal | lac', 'Pont • retour de pierre | bordPont', 'Pont • rive nord | chauxPont'):
            return 'X'
        if n.split(' |')[0].removeprefix('Pont • ') in (
                'façade du canal', 'façade des ateliers', 'façade du retour', 'mur du canal',
                'rive', 'deuxième arche', 'escalier', 'retombée'):
            return 'X'
        if starts('Pont • lierre') and n.split(' | ')[-1] not in ('écorce', 'ifPont', 'aiguilles', 'schistePont'):
            return 'X'
        return 'P'
    if i == 51:
        j = int(n[:2])
        return {4:'X', 5:'T', 6:'F'}.get(j, 'H' if 7 <= j <= 11 else 'E')
    if i in (52, 53, 57):
        return {53:'H', 58:'F', 59:'N', 60:'P', 75:'P', 76:'P', 77:'P', 78:'P',
                87:'F', 88:'F', 89:'F', 90:'F', 91:'F', 101:'X', 102:'P', 105:'P',
                109:'F', 110:'F', 148:'F', 149:'F', 150:'F', 152:'P', 153:'P',
                163:'P', 164:'P', 173:'T', 175:'P', 179:'P'}.get(int(n[:3]), 'E')
    if i == 58:
        return 'F' if starts('Сверка 91') else 'E'
    if i == 63:
        j = int(n.split()[-1])
        if j < 4060:
            return 'X'
        if j in (4505, 4507) or 4775 <= j <= 4834:
            return 'F'
        if j < 4203 or 4570 <= j <= 4581 or 4670 <= j <= 4685:
            return 'P'
        return 'E'
    if i == 66:
        if starts(('58 ', 'LXXIX · Brume de', 'LXXIX · Рассеян')):
            return 'F'
        if starts(('59 ', 'LXXIX · Фасад', 'LXXIX · Brume sur')):
            return 'N'
        if starts(('164 ', '175 ')):
            return 'P'
        return 'E'
    if i == 73:
        return 'X' if any(s in n for s in ('forest', 'FOREST', 'gate')) else 'E'
    if i not in (7,9,10,11,18,19,20,21,24,25,26,31,34,36,37,38,39,41,43,44,45,47,
                 54,55,56,60,62,64,67,68,69,70,71,72):
        raise ValueError(n)
    return 'E'
