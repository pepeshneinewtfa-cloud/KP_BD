-- views.sql
CREATE OR REPLACE VIEW player_match_summary AS
SELECT 
    p.name AS player_name,
    m.opponent,
    m.date,
    ps.goals,
    ps.assists
FROM player_stats ps
JOIN players p ON ps.player_id = p.id
JOIN matches m ON ps.match_id = m.id;

CREATE OR REPLACE VIEW coach_team_info AS
SELECT 
    c.name AS coach_name,
    COUNT(p.id) AS player_count
FROM coaches c
LEFT JOIN players p ON c.id = p.coach_id
GROUP BY c.id;

CREATE OR REPLACE VIEW match_results AS
SELECT 
    date,
    opponent,
    home_score,
    away_score,
    CASE
        WHEN home_score > away_score THEN 'Win'
        WHEN home_score < away_score THEN 'Loss'
        ELSE 'Draw'
    END AS result
FROM matches;

CREATE OR REPLACE VIEW top_scorers AS
SELECT name, total_goals
FROM players
ORDER BY total_goals DESC
LIMIT 5;