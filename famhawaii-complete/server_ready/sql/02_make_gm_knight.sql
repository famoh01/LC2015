-- Turn a freshly created Knight into "GM" (lv185, HP 9,999,999 / MP 999,999, title 95,
-- cowboy set + Double Fishbone +15). DB: famhawaii_db
-- HOW: create a Knight in game with a temp name (client blocks "GM"), log out,
--      set @tmp below, run this while that character is OFFLINE.
SET @tmp := 'Kris1';
SET @cid := (SELECT a_index FROM t_characters WHERE a_name=@tmp AND a_job=1 LIMIT 1);
SET @t := 2000000000;   -- item / title end time (year 2033) - timed items with a_used<=0 are deleted on login

-- Knight HP = 150 + 4*(2*(L-1)+STRpt) + 11*(2*(L-1)+CONpt); MP = 86 + 6*(2*(L-1)+INTpt) + 2*(2*(L-1)+CONpt)
-- L=185 -> HP 9,999,999 ; MP 999,992 (+7 from title 95 option = 999,999)
UPDATE t_characters SET a_name='GM', a_nick='GM', a_level=185, a_exp=0, a_admin=10, a_title_index=95,
  a_statpt_remain=0, a_statpt_str=2498563, a_statpt_dex=0, a_statpt_con=7, a_statpt_int=166158,
  a_hp=9999999, a_max_hp=9999999, a_mp=999999, a_max_mp=999999,
  a_wearing=' 2924 2920 1473 2921 -1 2922 2923 -1 -1 -1 -1 -1 15 15 15 15 0 15 15 0 0 0 0 0'
WHERE a_index=@cid;

-- wear slots: 0 hat 1 shirt 2 weapon 3 pants 4 shield 5 gloves 6 boots
DELETE FROM t_wear_inven WHERE a_char_index=@cid;
INSERT INTO t_wear_inven (a_char_index,a_wear_pos,a_item_idx,a_plus,a_flag,a_serial,a_used,a_used2) VALUES
(@cid,0,2924,15,0,CONCAT('9',LPAD(@cid,8,'0'),'00'),@t,0),   -- Cowboy hat (Knight)
(@cid,1,2920,15,0,CONCAT('9',LPAD(@cid,8,'0'),'01'),@t,0),   -- Cowboy shirt
(@cid,2,1473,15,0,CONCAT('9',LPAD(@cid,8,'0'),'02'),@t,0),   -- Double Fishbone (Knight dual sword)
(@cid,3,2921,15,0,CONCAT('9',LPAD(@cid,8,'0'),'03'),@t,0),   -- Cowboy pants
(@cid,5,2922,15,0,CONCAT('9',LPAD(@cid,8,'0'),'05'),@t,0),   -- Cowboy gloves
(@cid,6,2923,15,0,CONCAT('9',LPAD(@cid,8,'0'),'06'),@t,0);   -- Cowboy boots

DELETE FROM t_titlelist WHERE a_char_index=@cid;
INSERT INTO t_titlelist (a_char_index,a_title_index,a_endtime,a_custom_title_index) VALUES (@cid,95,@t,-1);

SELECT a_index,a_name,a_level,a_title_index FROM t_characters WHERE a_index=@cid;

-- Alternative gear (lv45 +15 Knight set): 806 helm, 802 body, 801 dual sword, 803 legs, 804 gloves, 805 boots (a_used=-1 OK)
