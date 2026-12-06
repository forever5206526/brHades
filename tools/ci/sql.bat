@echo off

rem MySQL database setup

rem Use the `MYSQL_PWD` environment variable to avoid insecure warning.
set MYSQL_PWD=%DB_ROOTPW%

%MYSQL% -u %DB_ROOT% -e "CREATE DATABASE %DB_NAME%;"
%MYSQL% -u %DB_ROOT% %DB_NAME% -e "source sql-files\hadepanda_full_install.sql"
%MYSQL% -u %DB_ROOT% %DB_NAME% -e "source sql-files\hadepanda_pre_all_in_one.sql"
%MYSQL% -u %DB_ROOT% %DB_NAME% -e "source sql-files\hadepanda_re_all_in_one.sql"
%MYSQL% -u %DB_ROOT% -e "GRANT SELECT,INSERT,UPDATE,DELETE ON %DB_NAME%.* TO '%DB_USER%'@'%DB_HOST%' IDENTIFIED BY '%DB_USERPW%';"
