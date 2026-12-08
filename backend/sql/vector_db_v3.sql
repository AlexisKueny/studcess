-- Event trigger: ensure_rls
CREATE OR REPLACE FUNCTION rls_auto_enable()
RETURNS EVENT_TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog
AS $$
DECLARE
  cmd record;
  tbl name;
BEGIN
  FOR cmd IN
    SELECT *
    FROM pg_event_trigger_ddl_commands()
    WHERE command_tag IN ('CREATE TABLE', 'CREATE TABLE AS', 'SELECT INTO')
      AND object_type IN ('table','partitioned table')
  LOOP
     IF cmd.schema_name IS NOT NULL AND cmd.schema_name IN ('public') AND cmd.schema_name NOT IN ('pg_catalog','information_schema') AND cmd.schema_name NOT LIKE 'pg_toast%' AND cmd.schema_name NOT LIKE 'pg_temp%' THEN
      BEGIN
        SELECT c.relname INTO tbl FROM pg_catalog.pg_class c WHERE c.oid = cmd.objid;
        EXECUTE format('alter table if exists %I.%I enable row level security', cmd.schema_name, tbl);
        RAISE LOG 'rls_auto_enable: enabled RLS on %', cmd.object_identity;
      EXCEPTION
        WHEN OTHERS THEN
          RAISE LOG 'rls_auto_enable: failed to enable RLS on %', cmd.object_identity;
      END;
     ELSE
        RAISE LOG 'rls_auto_enable: skip % (either system schema or not in enforced list: %.)', cmd.object_identity, cmd.schema_name;
     END IF;
  END LOOP;
END;
$$;

DROP EVENT TRIGGER IF EXISTS ensure_rls;
CREATE EVENT TRIGGER ensure_rls
ON ddl_command_end
WHEN TAG IN ('CREATE TABLE', 'CREATE TABLE AS', 'SELECT INTO')
EXECUTE FUNCTION rls_auto_enable();

create extension if not exists vector;

-- reset functions
drop function if exists match_chunks(vector, text, float, int, text, text, text);
drop function if exists match_chunks(vector, text, float, int, text, text, text, text);
drop function if exists reset_eval_tables();

-- enums
do $$ begin
  create type course as enum ('calculus', 'programming');
exception when duplicate_object then null;
end $$;

do $$ begin
  create type content_type as enum ('theory', 'exercises', 'exam');
exception when duplicate_object then null;
end $$;

do $$ begin
  create type language as enum ('fr', 'en');
exception when duplicate_object then null;
end $$;

-- tables
create table if not exists documents(
  id uuid primary key default gen_random_uuid(),
  title text not null,
  source_path text not null,
  file_hash text unique not null,
  course course not null,
  content_type content_type not null,
  language language not null,
  page_count int,
  created_at timestamptz not null default now()
);

create table if not exists chunks(
  id               uuid primary key default gen_random_uuid(),
  document_id      uuid not null references documents(id) on delete cascade,
  chunk_index      int not null,
  content          text not null,
  embedded_text    text not null,
  heading_path     text,
  topic            text,
  pages            int[],
  content_hash     text not null,
  embedding        vector not null,
  created_at       timestamptz not null default now(),
  embedding_model  text not null,

  unique(document_id,embedding_model,chunk_index)
);

-- view to support classification by topics
create or replace view course_topics_view as
select distinct d.course, c.topic
from chunks c
join documents d on d.id = c.document_id
where c.topic is not null;

-- Study plan management (non vector)
create table if not exists study_plans (
    id uuid primary key default gen_random_uuid(),
    exam_name text not null unique,
    course course not null,
    exam_date date,
    description text not null default '',
    created_at timestamptz not null default now()
);

create table if not exists study_plan_topics (
  plan_id     uuid not null references study_plans(id) on delete cascade,
  name        text not null,
  created_at  timestamptz not null default now(),
  primary key (plan_id, name)
);

create table if not exists generated_content (
  plan_id     uuid not null references study_plans(id) on delete cascade,
  topic       text not null,
  language    language not null,
  schema_name text not null,
  content     jsonb not null,
  created_at  timestamptz not null default now(),
  primary key (plan_id, topic, language, schema_name)
);

--- functions ---
create or replace function match_chunks(
  query_embedding vector,
  embedding_model_filter text,
  match_threshold float,
  match_count int default 5,
  course_filter text default null,
  content_type_filter text default null,
  language_filter text default null,
  topic_filter text default null
)
returns table (
  id uuid,
  document_id uuid,
  source_path text,
  content text,
  similarity float
)
language sql
stable
as $$
  select
    c.id,
    c.document_id,
    d.source_path,
    c.content,
    1 - (c.embedding <=> query_embedding) as similarity
  from chunks c
  join documents d on d.id = c.document_id
  where c.embedding_model = embedding_model_filter
    and 1 - (c.embedding <=> query_embedding) > match_threshold
    and (course_filter is null or d.course::text = course_filter)
    and (content_type_filter is null or d.content_type::text = content_type_filter)
    and (language_filter is null or d.language::text = language_filter)
    and (topic_filter is null or c.topic = topic_filter)
  order by c.embedding <=> query_embedding
  limit match_count;
$$;

create or replace function reset_eval_tables()
returns void
language sql
as $$
  truncate table chunks, documents restart identity cascade;
$$;