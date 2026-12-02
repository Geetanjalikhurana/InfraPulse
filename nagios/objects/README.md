The live Nagios objects are rendered by Ansible from
`ansible/roles/nagios/templates/infrapulse_lab.cfg.j2` so that they always match
the inventory. Put any extra hand-written object files here and copy them to
`/etc/nagios4/conf.d/` if you need them.
