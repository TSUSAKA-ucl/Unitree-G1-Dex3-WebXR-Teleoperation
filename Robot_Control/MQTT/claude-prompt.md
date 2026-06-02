```
================================================================
mosquittoをブローカーとしてpaho.mqttでのコミュニケーションをサポートするPythonのclass定義がありますが、いつくか問題点があり修正したいです。
問題点1. mqttと関係ないshared memoryの操作が同一クラスのフラットなメソッドに入っている(多分subscribeしたメッセージをsharedメモリーに書き込んでいる)。そのためsharedメモリーの構造とMQTTで定義した手順が同一コードに混ざってMQTTで実現している手順を別のシステムに移植できない
問題点2. 本来、constructor引数かなにかでオブジェクトに設定すべきであろうMQTT_LOCAL_SERVER, MQTT_UCLAB_SERVER, ROBOT_TYPE, ROBOT_UUIDなどを環境変数から取り込むコードになっている。そもそもMQTT_LOCAL_SERVER,MQTT_UCLAB_SERVERの区別が必要かどうかわからない
問題点3. message_callback_addを使わずにon_messageで独自にパーズしているためコードが読みにくく改造しづらい
問題点4. 可変トピック名のsubscribe宣言をon_messageの内部だけで行っているため再コネクトした時にそれらのトピックがsubscribeされなくなる
問題点5. MQTT_RECV_TOPICを受信して、その後sub/pubするトピックを決めて、定期的にpub/subする仕様と思われるが、それを停止するトピックが定義されていない

特に問題点1,2をまず修正したいですが、修正コードでなく提示コードを読んで修正方針を書いてください。コードは次のダイアログにコピーペーストすれば良いですか、べっとアップロードする方法がありますか
================================================================
```python import argparse import json import multiprocessing.shared_memory as sm import os import time from datetime import datetime import numpy as np from dotenv import load_dotenv from paho.mqtt import client as mqtt load_dotenv(os.path.join(os.path.dirname(__file__), '.env')) ROBOT_TYPE = os.g
以下略
pasted
================================================================
問題点1と問題点2の修正案では、MQTT_Clientに紛れ込んでいる、robotとのインターフェースおよびMQTTシステムのコンフィギュレーションを、それぞれクラスオブジェクトとして分離するとですね。Pythonの場合、MQTT_ClientはRobotStateBufferの型の全容を知る必要はなく(importする必要もなく)提示された6個のメソッドが実装されていれば、どのようなクラスのオブジェクトでも構わないことになりますか。ファイルとしてMQTT_Client用とRobotStateBuffer用は互いのimport関係は無しで実装できますか
================================================================
typingのProtocolを知りません。つけるとどのような良いことがありますか
================================================================
提示されたMQTT_Clientを使用する側はMQTTConfigを定義することになりますが、dataclassのMQTTConfigの定義も別ファイルにしてmqtt_client.pyとは別にimportしたほうが良いですか
================================================================
では、この方針でmqtt_client.pyとrobot_state_buffer.pyを作成してください
================================================================
============== ここで3ファイルのソースコードを出力 多数回試行あり=================
================================================================
mqtt_client.pyで、on_ctrl_topicがどのような経路でself.current_ctrl_topicのcallbackとして登録されるのかわかりません。その部分のコードは省略されていますか?
もう1件、mqtt_client.pyのon_ctrl_topic内でmqttメッセージのペイロードの簡単なパーズが入っていますが、ロボット構造dependのペイロードのパーズ部分もrobot_state_buffer.py側に切り出して、subscribeするctrl_topicのペイロードとpublishするrobot_msgのheadも含めてペイロード全体を別ファイル(robot__state_buffer.pyなど)で変更可能にしたいです
================================================================
======== ここで「予期せぬ容量制限により....」表示 proを進められる ========
======== 長時間まって同じプロンプトを再度送信して日本語の回答を得る ========
================================================================
robot_state_buffer.pyのままで良いです。修正コードを出力してください
================================================================
======== 再度「予期せぬ容量制限により....」表示 proを進められる ========
```
