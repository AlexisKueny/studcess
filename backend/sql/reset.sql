drop table if exists study_plan_topics, study_plans, chunks, documents cascade;
drop function if exists match_chunks(vector, text, float, int, text, text, text);
drop function if exists reset_eval_tables();
drop type if exists course, content_type, language cascade;
drop table if exists study_plan_topics, study_plans, chunks, topics, documents cascade;