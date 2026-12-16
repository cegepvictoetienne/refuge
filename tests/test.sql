-- Active: 1797011197829@@127.0.0.1@3306
SELECT nom, count(*) FROM animaux a left join photos p on p.animal = a.id GROUP BY nom;