create extension if not exists vector;
drop type if exists course,content_type,language cascade;

-- enums
create type course as enum ('calculus','programming');

create type content_type as enum ('theory','exercises','exam');

create type language as enum ('fr','en');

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
  pages            int[],
  content_hash     text unique not null,
  embedding        vector not null,
  created_at       timestamptz not null default now(),
  unique (document_id, content_hash),
  unique (document_id, chunk_index)
);

create or replace function match_chunks(
  query_embedding vector,
  match_threshold float,
  match_count int default 5,
  course_filter text default null,
  content_type_filter text default null,
  language_filter text default null
)
returns table (
    id uuid, 
    document_id uuid,
    content text,
    similarity float
)
language sql stable
as $$
    select 
      c.id, 
      c.document_id,
      c.content, 
      -- <=> is the cosine distance
      1 - (c.embedding <=> query_embedding) as similarity
  from chunks c
  join documents d on d.id = c.document_id
  where 1 - (c.embedding <=> query_embedding) > match_threshold
    and (course_filter is null or d.course::text = course_filter)
    and (content_type_filter is null or d.content_type::text = content_type_filter)
    and (language_filter is null or d.language::text = language_filter)
  order by c.embedding <=> query_embedding 
  limit match_count;
$$;

create or replace function reset_eval_tables()
returns void
language sql
as $$
  truncate table chunks, documents restart identity cascade;
$$;