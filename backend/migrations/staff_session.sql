-- Apply after provisioning the rescue_server login. No direct Auth table grants.
CREATE SCHEMA IF NOT EXISTS rescue_private;
REVOKE ALL ON SCHEMA rescue_private FROM PUBLIC;
GRANT USAGE ON SCHEMA rescue_private TO rescue_server, authenticated;
CREATE OR REPLACE FUNCTION rescue_private.active_staff(subject uuid, sid uuid)
RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $$
  SELECT EXISTS (
    SELECT 1 FROM auth.sessions s
    WHERE s.id = sid AND s.user_id = subject
      AND (s.not_after IS NULL OR s.not_after > pg_catalog.now())
  )
$$;
REVOKE ALL ON FUNCTION rescue_private.active_staff(uuid,uuid) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION rescue_private.active_staff(uuid,uuid) TO rescue_server;
CREATE OR REPLACE FUNCTION rescue_private.current_session_active()
RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER SET search_path = ''
AS $$
  SELECT rescue_private.active_staff(auth.uid(), (auth.jwt()->>'session_id')::uuid)
$$;
REVOKE ALL ON FUNCTION rescue_private.current_session_active() FROM PUBLIC, anon;
GRANT EXECUTE ON FUNCTION rescue_private.current_session_active() TO authenticated;
ALTER POLICY staff_signals ON public.rescue_signals TO authenticated
USING (tenant = (select auth.jwt()->'app_metadata'->>'tenant')
  AND (select auth.jwt()->'app_metadata'->>'role') IN ('agent','admin')
  AND (select rescue_private.current_session_active()));
