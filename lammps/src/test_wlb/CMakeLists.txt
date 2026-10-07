waLBerla_link_files_to_builddir( *.prm  *.py)

waLBerla_add_executable ( NAME ExampleApp
                          FILES ExampleApp.cpp
                          DEPENDS blockforest core field lbm geometry timeloop gui )

