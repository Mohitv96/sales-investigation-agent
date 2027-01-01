-- Read-only login for the agent. Choose your own password.
CREATE ROLE agent_reader LOGIN PASSWORD 'choose_a_password';
GRANT USAGE ON SCHEMA public TO agent_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO agent_reader;
