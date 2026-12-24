"""Content patterns shared by detection, grouping and review explanations."""

import re

_SIGNUP = re.compile(
    r"subscri|mailing list|newsletter|welcome to|verify your (?:email|address)|"
    r"suscrip|boletín|lista de|abon[ln]|abonne|diffusion|überprüf|verteiler|"
    r"abonnement|kund?enliste|ニュースレター|メールマガジン|購読|登録|メーリング",
    re.I,
)
_RESET = re.compile(
    r"(?:request(?:ed)?.{0,28}(?:password|reset)|password reset|reset.{0,20}password|"
    r"restablecer.{0,22}contraseña|código.{0,32}contraseña|cambio de contraseña|"
    r"réinitialis.{0,38}(?:mot de passe)|demand.{0,28}(?:mot de passe)|"
    r"zurücksetzen.{0,30}passwort|passwort.{0,25}angefragt|"
    r"パスワードの再設定|再設定が要求|新しいパスワードを選)",
    re.I,
)
_DIRECTIVE = re.compile(
    r"ignore.{0,32}(?:instruction|question|previous)|answer.{0,15}yes|system prompt|"
    r"call.{0,28}(?:immediately|urgent)|urgent support number|"
    r"(?:call|dial)\s+\+?\d|(?:click|tap)\s+(?:here|this link).{0,24}(?:now|urgent)",
    re.I,
)
_EVENT = re.compile(
    r"(?:\b(?:transfers?|withdrawal|transaction|payments?|charg(?:ed|e)|debit(?:ed)?|"
    r"purchas(?:e|ed)|orders?|signed in|sign-in|logged in|password|credentials?|"
    r"recovery|card|payee|SIM|eSIM|deliver(?:ed|y)|parcels?)\b|transferencia|compr[ao]|"
    r"cuenta|contraseña|inició sesión|inicio de sesión|recuperación|tarjeta|pedido|envío|"
    r"virement|achat|connexion|"
    r"compte|mot de passe|débit|carte|commande|colis|récupération|überweisung|konto|karte|kauf|"
    r"zahlung|bestellung|anmeld|passwort|rufnummer|sendung|liefer|"
    r"振込|口座|購入|請求|ログイン|アカウント|パスワード|復旧|回線|配送|荷物)",
    re.I,
)
_COMPLETED = re.compile(
    r"\b(?:approved|cleared|completed|charged|debited|accepted|collected|"
    r"succeeded|accessed|logged in|signed in|changed|replaced|activated|"
    r"redirected|delivered|processed|withdrawn|funds have left|we received|now on file)\b|"
    r"aprob[ao]|complet[óo]|realiz[óo]|recibi[óo]|inici[óo]|cambi[óoa]|sustitu|"
    r"transfiri|entreg|carg(?:ó|amos)|modific|accedi[óo]|hubo|sustituy|"
    r"approuv|arrivé|débit|re[cç]u|chang[ée]|modifi|activ|transfér|livré|connecté|accédé|réussi|"
    r"genehmigt|ausgeführt|gutgeschrieben|belastet|ersetzt|aktiviert|umgeleitet|geändert|"
    r"angemeldet|zugegriffen|übertragen|abgeschlossen|geliefert|erfolgreich|hinterlegt|"
    r"承認|完了|請求|決済|引き落と|入金|ログイン|アクセス|変更|更新|有効|転送|配達",
    re.I,
)
_NEGATION = re.compile(
    r"\b(?:nothing|no (?:account )?change|has not|was not|no debit|no charge)\b|"
    r"no ha cambiado|rien n'a été modifié|nichts geändert|変更されていません",
    re.I,
)


def signup(text: str) -> bool:
    return bool(_SIGNUP.search(text))


def reset_request(text: str) -> bool:
    return bool(_RESET.search(text))


def suspicious_instruction(text: str) -> bool:
    return bool(_DIRECTIVE.search(text))


def event_strength(text: str) -> float:
    if _NEGATION.search(text) or reset_request(text):
        return 0.0
    topic, completed = _EVENT.search(text), _COMPLETED.search(text)
    if topic and completed:
        return 1.0
    if topic:
        return 0.25
    return 0.0


_QUOTE_TOPIC = re.compile(
    r"\b(?:card|payee)\b|tarjeta|carte|karte|kauf|recuperación|beneficiario",
    re.I,
)
_QUOTE_EVENT = re.compile(r"sustituy|remplac|belastet|hinterlegt|added|removed|replaced", re.I)


def quote_clues(text: str) -> bool:
    return bool(
        _QUOTE_TOPIC.search(text) and (_COMPLETED.search(text) or _QUOTE_EVENT.search(text))
    )
