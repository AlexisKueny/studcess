create extension if not exists vector;

-- reset functions
drop function match_chunks(vector, text, float, int, text, text, text, text);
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

alter type course add value 'computer_architecture'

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

create table if not exists question_attempts (
  plan_id         uuid not null references study_plans(id) on delete cascade,
  topic           text not null,
  schema_name     text not null,
  question_index  int not null,
  correct         boolean not null,
  created_at      timestamptz not null default now(),
  primary key (plan_id, topic, schema_name, question_index)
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
  content_type text,
  heading_path text,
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
    d.content_type::text,
    c.heading_path,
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