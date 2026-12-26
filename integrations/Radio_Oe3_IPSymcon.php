<?php
declare(strict_types=1);

/**
 * Startet vorbereitete Alexa-Routinen über das bestehende Echo Remote 2.
 * Kein Radiostream, keine Aufnahme, keine Zugangsdaten in diesem Skript.
 * Standardmäßig nur Vorschau. Manuell in IP-Symcon konfigurieren.
 * Aufruf von einem eigenen Skript: IPS_RunScriptEx($scriptId, ['RadioAction' => 'oe3_kueche']);
 */

$enabled = false; // Erst nach manuellem Alexa-Routinentest aktivieren.
$actions = [
    'oe3_kueche' => ['routine' => 'Ö3 Küche', 'echoDeviceId' => 0],
    'oe3_bad' => ['routine' => 'Ö3 Bad', 'echoDeviceId' => 0],
    'oe3_haus' => ['routine' => 'Ö3 Ganzes Haus', 'echoDeviceId' => 0],
    'radio_haus_stopp' => ['routine' => 'Radio Ganzes Haus stoppen', 'echoDeviceId' => 0],
];

$action = (string) ($_IPS['RadioAction'] ?? 'preview');
if ($action === 'preview') {
    echo json_encode(['enabled' => $enabled, 'actions' => $actions],
        JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
    return;
}
if (!isset($actions[$action])) {
    throw new InvalidArgumentException('Unbekannte RadioAction: ' . $action);
}

$entry = $actions[$action];
if (!$enabled) {
    echo 'Vorschau: ' . $entry['routine'] . ' – keine Geräteaktion.';
    return;
}

$deviceId = (int) $entry['echoDeviceId'];
if ($deviceId <= 0 || !IPS_InstanceExists($deviceId)) {
    throw new RuntimeException('Echo-Device-Instanz-ID konfigurieren.');
}
$inst = IPS_GetInstance($deviceId);
if (strtoupper((string) ($inst['ModuleInfo']['ModuleID'] ?? '')) !==
    '{496AB8B5-396A-40E4-AF41-32F4C48AC90D}' ||
    (int) ($inst['InstanceStatus'] ?? 0) !== 102) {
    throw new RuntimeException('Keine aktive Echo Remote 2 Device-Instanz.');
}
if (!function_exists('ECHOREMOTE_StartAlexaRoutineByName')) {
    throw new RuntimeException('Echo Remote 2 Routinenfunktion fehlt.');
}

$accepted = ECHOREMOTE_StartAlexaRoutineByName($deviceId, (string) $entry['routine']);
if (!$accepted) {
    throw new RuntimeException('Routine nicht erfolgreich an Alexa übergeben.');
}
echo 'Routine an Alexa übergeben: ' . $entry['routine'] .
    '. Tatsächliche Wiedergabe muss am Echo geprüft werden.';
