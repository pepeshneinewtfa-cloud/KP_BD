-- triggers.sql
DELIMITER $$

CREATE TRIGGER update_player_goals
AFTER INSERT ON player_stats
FOR EACH ROW
BEGIN
    UPDATE players
    SET total_goals = total_goals + NEW.goals
    WHERE id = NEW.player_id;
END$$

CREATE TRIGGER delete_player_stats
BEFORE DELETE ON players
FOR EACH ROW
BEGIN
    DELETE FROM player_stats WHERE player_id = OLD.id;
END$$

DELIMITER ;