-- PowerShell: Get-Content seed.sql | docker compose exec -T db psql -U assistant
BEGIN;
INSERT INTO organizations (name) VALUES ('Juniper Lane Lamps') ON CONFLICT DO NOTHING;
INSERT INTO users (org_id, email)
SELECT id, 'yamen@harborpine.example' FROM organizations WHERE name = 'Harbor & Pine'
ON CONFLICT DO NOTHING;
INSERT INTO documents (org_id, title, body)
SELECT id, 'Lamp care', 'Dust once a week.' FROM organizations WHERE name = 'Juniper Lane Lamps';
COMMIT;

SELECT d.title, o.name AS organization
FROM documents AS d
JOIN organizations AS o ON o.id = d.org_id
ORDER BY o.name, d.title;